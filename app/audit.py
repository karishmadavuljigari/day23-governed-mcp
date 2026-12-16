
import hashlib
import hmac
import logging
import os
import re

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("governed_mcp.audit")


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

    logger.info(
        "query_audit user_ref=%s query=%s outcome=%s rows=%d duration_ms=%.2f",
        audit_user,
        safe_query_type,
        outcome,
        max(0, row_count),
        max(0, duration_ms),
    )
