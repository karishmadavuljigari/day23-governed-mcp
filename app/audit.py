
"""Privacy-conscious, hash-chained audit logging."""

import hashlib
import hmac
import json
import logging
import os
import re
import threading
from datetime import UTC, datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("governed_mcp.audit")
_audit_lock = threading.Lock()

GENESIS_HASH = "0" * 64


def _canonical_json(event: dict) -> str:
    """Serialize an event consistently for hashing."""
    return json.dumps(
        event,
        sort_keys=True,
        separators=(",", ":"),
    )


def verify_audit_log(path: str | Path) -> bool:
    """Verify the audit file's hash chain."""
    audit_path = Path(path)

    if not audit_path.exists():
        return True

    previous_hash = GENESIS_HASH

    with audit_path.open("r", encoding="utf-8") as audit_file:
        for line in audit_file:
            try:
                event = json.loads(line)
                stored_hash = event.pop("event_hash")
                if event.get("previous_hash") != previous_hash:
                    return False

                expected_hash = hashlib.sha256(
                    (previous_hash + _canonical_json(event)).encode("utf-8")
                ).hexdigest()

                if not hmac.compare_digest(stored_hash, expected_hash):
                    return False

                previous_hash = stored_hash

            except (ValueError, KeyError, TypeError):
                return False

    return True


def _last_event_hash(path: Path) -> str:
    """Return the last hash after verifying the existing audit history."""
    if not path.exists():
        return GENESIS_HASH

    if not verify_audit_log(path):
        raise ValueError("Existing audit log failed integrity verification")

    previous_hash = GENESIS_HASH

    with path.open("r", encoding="utf-8") as audit_file:
        for line in audit_file:
            previous_hash = json.loads(line)["event_hash"]

    return previous_hash


def audit_query(
    user_id: str,
    query_type: str,
    outcome: str,
    row_count: int = 0,
    duration_ms: float = 0.0,
) -> None:
    """Log minimal metadata without exposing employee identifiers."""

    audit_key = os.getenv("AUDIT_HMAC_KEY")

    if not audit_key:
        raise ValueError("AUDIT_HMAC_KEY is not configured")

    if len(audit_key.encode("utf-8")) < 32:
        raise ValueError("AUDIT_HMAC_KEY must be at least 32 bytes")

    audit_user = hmac.new(
        audit_key.encode("utf-8"),
        user_id.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:16]

    safe_query_type = re.sub(
        r"[^A-Za-z0-9_-]",
        "_",
        query_type,
    )[:50]

    if outcome not in {"allowed", "denied", "error"}:
        outcome = "error"

    safe_rows = max(0, row_count)
    safe_duration = max(0.0, duration_ms)

    logger.info(
        "query_audit user_ref=%s query=%s outcome=%s rows=%d duration_ms=%.2f",
        audit_user,
        safe_query_type,
        outcome,
        safe_rows,
        safe_duration,
    )

    audit_path = Path(
        os.getenv("AUDIT_LOG_PATH", "logs/security_audit.jsonl")
    )
    audit_path.parent.mkdir(parents=True, exist_ok=True)

    with _audit_lock:
        previous_hash = _last_event_hash(audit_path)

        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "user_ref": audit_user,
            "query": safe_query_type,
            "outcome": outcome,
            "rows": safe_rows,
            "duration_ms": round(safe_duration, 2),
            "previous_hash": previous_hash,
        }

        event_hash = hashlib.sha256(
            (previous_hash + _canonical_json(event)).encode("utf-8")
        ).hexdigest()

        event["event_hash"] = event_hash

        with audit_path.open("a", encoding="utf-8") as audit_file:
            audit_file.write(_canonical_json(event) + "\n")
            audit_file.flush()
            os.fsync(audit_file.fileno())
