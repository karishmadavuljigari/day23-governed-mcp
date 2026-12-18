import pytest

from app.security import (
    SecurityError,
    check_kill_switch,
    validate_leave_summary_output,
    validate_text_input,
)


def test_valid_input_is_returned():
    assert validate_text_input("  hello  ") == "hello"


def test_empty_input_is_rejected():
    with pytest.raises(SecurityError):
        validate_text_input("   ")


def test_oversized_input_is_rejected():
    with pytest.raises(SecurityError):
        validate_text_input("a" * 501)


def test_non_text_input_is_rejected():
    with pytest.raises(SecurityError):
        validate_text_input(123)


def test_control_characters_are_rejected():
    with pytest.raises(SecurityError):
        validate_text_input("hello\x00world")


def test_kill_switch_disabled_by_default(monkeypatch):
    monkeypatch.delenv("GLOBAL_KILL_SWITCH", raising=False)
    check_kill_switch()


def test_kill_switch_blocks_execution(monkeypatch):
    monkeypatch.setenv("GLOBAL_KILL_SWITCH", "true")

    with pytest.raises(SecurityError):
        check_kill_switch()

from app.security import RequestQuota


def test_request_quota_allows_requests_within_limit():
    quota = RequestQuota(limit=2, window_seconds=60)

    quota.check("EMP001")
    quota.check("EMP001")


def test_request_quota_blocks_excess_requests():
    quota = RequestQuota(limit=2, window_seconds=60)

    quota.check("EMP001")
    quota.check("EMP001")

    with pytest.raises(SecurityError, match="quota"):
        quota.check("EMP001")


def test_request_quota_isolated_between_users():
    quota = RequestQuota(limit=1, window_seconds=60)

    quota.check("EMP001")
    quota.check("EMP002")

from app.security import CircuitBreaker


def test_circuit_breaker_allows_calls_initially():
    breaker = CircuitBreaker(failure_limit=3)

    breaker.check()


def test_circuit_breaker_opens_after_failure_limit():
    breaker = CircuitBreaker(failure_limit=3)

    breaker.record_failure()
    breaker.record_failure()
    breaker.record_failure()

    with pytest.raises(SecurityError, match="Circuit breaker"):
        breaker.check()


def test_circuit_breaker_resets_after_cooldown():
    breaker = CircuitBreaker(failure_limit=2, reset_seconds=0)

    breaker.record_failure()
    breaker.record_failure()

    # Zero-second cooldown allows the next check to reset the circuit.
    breaker.check()
    breaker.check()


def test_circuit_breaker_success_resets_failures():
    breaker = CircuitBreaker(failure_limit=2)

    breaker.record_failure()
    breaker.record_success()

    breaker.record_failure()
    breaker.check()


def test_output_validator_accepts_valid_rows():
    rows = [("EMP001", "EARNED", 4, 16)]

    result = validate_leave_summary_output(rows)

    assert result == [
        {
            "leave_type": "EARNED",
            "days_used": 4,
            "days_remaining": 16,
        }
    ]


def test_output_validator_ignores_extra_columns():
    rows = [("EMP001", "EARNED", 4, 16, "secret")]

    result = validate_leave_summary_output(rows)

    assert "secret" not in str(result)


def test_output_validator_rejects_negative_values():
    rows = [("EMP001", "EARNED", -4, 16)]

    with pytest.raises(SecurityError):
        validate_leave_summary_output(rows)


def test_output_validator_rejects_malformed_rows():
    rows = [("EMP001", "EARNED", 4)]

    with pytest.raises(SecurityError):
        validate_leave_summary_output(rows)

def test_runaway_request_loop_is_contained():
    quota = RequestQuota(limit=10, window_seconds=60)

    allowed_requests = 0

    for _ in range(100):
        try:
            quota.check("EMP001")
            allowed_requests += 1
        except SecurityError:
            break

    assert allowed_requests == 10