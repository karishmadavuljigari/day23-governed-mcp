"""Security guardrails for the governed MCP server."""

import os
import re
import threading
import time
from collections import defaultdict, deque


class SecurityError(Exception):
    """Raised when a security guardrail blocks an operation."""


def validate_text_input(value: str, max_length: int = 500) -> str:
    """Reject invalid or oversized text input."""

    if not isinstance(value, str):
        raise SecurityError("Input must be text")

    value = value.strip()

    if not value:
        raise SecurityError("Input cannot be empty")

    if len(value) > max_length:
        raise SecurityError("Input exceeds the allowed length")

    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", value):
        raise SecurityError("Input contains invalid control characters")

    return value


def check_kill_switch() -> None:
    """Block tool execution when the global kill switch is enabled."""

    enabled = os.getenv("GLOBAL_KILL_SWITCH", "false").lower()

    if enabled in {"true", "1", "yes", "on"}:
        raise SecurityError("Tool execution is globally disabled")


class RequestQuota:
    """Limit requests per user within a rolling time window."""

    def __init__(self, limit: int = 10, window_seconds: int = 60):
        self.limit = limit
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
        self.lock = threading.Lock()

    def check(self, user_id: str) -> None:
        """Allow a request only if the user is within their quota."""

        now = time.monotonic()

        with self.lock:
            user_requests = self.requests[user_id]

            while (
                user_requests
                and now - user_requests[0] >= self.window_seconds
            ):
                user_requests.popleft()

            if len(user_requests) >= self.limit:
                raise SecurityError("Request quota exceeded")

            user_requests.append(now)


class CircuitBreaker:
    """Temporarily block calls after repeated dependency failures."""

    def __init__(self, failure_limit: int = 3, reset_seconds: int = 30):
        self.failure_limit = failure_limit
        self.reset_seconds = reset_seconds
        self.failures = 0
        self.opened_at = None
        self.lock = threading.Lock()

    def check(self) -> None:
        """Reject calls while the circuit is open."""

        with self.lock:
            if self.opened_at is None:
                return

            if time.monotonic() - self.opened_at < self.reset_seconds:
                raise SecurityError("Circuit breaker is open")

            # Allow a new attempt after the reset period.
            self.failures = 0
            self.opened_at = None

    def record_success(self) -> None:
        """Reset the failure count after a successful operation."""

        with self.lock:
            self.failures = 0
            self.opened_at = None

    def record_failure(self) -> None:
        """Count failures and open the circuit at the configured limit."""

        with self.lock:
            self.failures += 1

            if self.failures >= self.failure_limit:
                self.opened_at = time.monotonic()

def validate_leave_summary_output(rows):
    """Validate database rows before returning them from an MCP tool."""

    import math

    validated = []

    if not isinstance(rows, (list, tuple)):
        raise SecurityError("Invalid leave summary response")

    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) < 4:
            raise SecurityError("Invalid leave summary row structure")

        leave_type = row[1]
        days_used = row[2]
        days_remaining = row[3]

        if not isinstance(leave_type, str) or not leave_type.strip():
            raise SecurityError("Invalid leave type")

        if isinstance(days_used, bool) or not isinstance(
            days_used, (int, float)
        ):
            raise SecurityError("Invalid days used value")

        if isinstance(days_remaining, bool) or not isinstance(
            days_remaining, (int, float)
        ):
            raise SecurityError("Invalid days remaining value")

        if (
            not math.isfinite(days_used)
            or not math.isfinite(days_remaining)
            or days_used < 0
            or days_remaining < 0
        ):
            raise SecurityError("Invalid leave day values")

        validated.append({
            "leave_type": leave_type.strip(),
            "days_used": days_used,
            "days_remaining": days_remaining,
        })

    return validated