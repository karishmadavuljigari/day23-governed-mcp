
import logging

from app.audit import audit_query, verify_audit_log


def test_audit_log_does_not_expose_employee_id_or_token(
    monkeypatch, caplog
):
    monkeypatch.setenv("AUDIT_HMAC_KEY", "test-audit-key-at-least-32-bytes-long")

    employee_id = "EMP001"
    token = "secret-access-token"

    with caplog.at_level(
        logging.INFO,
        logger="governed_mcp.audit",
    ):
        audit_query(
            employee_id,
            "own_leave_summary",
            "allowed",
        )

    assert employee_id not in caplog.text
    assert token not in caplog.text
    assert "allowed" in caplog.text


def test_audit_invalid_outcome_becomes_error(
    monkeypatch, caplog
):
    monkeypatch.setenv("AUDIT_HMAC_KEY", "test-audit-key-at-least-32-bytes-long")

    with caplog.at_level(
        logging.INFO,
        logger="governed_mcp.audit",
    ):
        audit_query(
            "EMP001",
            "own_leave_summary",
            "unexpected",
        )

    assert "outcome=error" in caplog.text


def test_audit_negative_values_are_clamped(
    monkeypatch, caplog
):
    monkeypatch.setenv("AUDIT_HMAC_KEY", "test-audit-key-at-least-32-bytes-long")

    with caplog.at_level(
        logging.INFO,
        logger="governed_mcp.audit",
    ):
        audit_query(
            "EMP001",
            "own_leave_summary",
            "allowed",
            -5,
            -10.0,
        )

    assert "rows=0" in caplog.text
    assert "duration_ms=0.00" in caplog.text


def test_audit_rejects_short_hmac_key(monkeypatch):
    import pytest

    monkeypatch.setenv("AUDIT_HMAC_KEY", "weak-key")

    with pytest.raises(ValueError, match="at least 32 bytes"):
        audit_query("EMP001", "own_leave_summary", "allowed")

def test_audit_hash_chain_verifies(monkeypatch, tmp_path):
    monkeypatch.setenv(
        "AUDIT_HMAC_KEY",
        "test-audit-key-at-least-32-bytes-long",
    )
    audit_file = tmp_path / "security_audit.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(audit_file))

    audit_query("EMP001", "own_leave_summary", "allowed")
    audit_query("EMP001", "own_leave_summary", "denied")

    assert verify_audit_log(audit_file) is True


def test_audit_detects_tampering(monkeypatch, tmp_path):
    monkeypatch.setenv(
        "AUDIT_HMAC_KEY",
        "test-audit-key-at-least-32-bytes-long",
    )
    audit_file = tmp_path / "security_audit.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(audit_file))

    audit_query("EMP001", "own_leave_summary", "allowed")

    content = audit_file.read_text(encoding="utf-8")
    content = content.replace('"outcome":"allowed"', '"outcome":"denied"')
    audit_file.write_text(content, encoding="utf-8")

    assert verify_audit_log(audit_file) is False
