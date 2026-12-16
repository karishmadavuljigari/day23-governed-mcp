import pytest

from app.connectors.snowflake_connector import fetch_leave_summary


def test_snowflake_rejects_sql_injection_in_employee_id():
    class FakeConnection:
        def cursor(self):
            raise AssertionError("SQL must not execute")

    malicious_id = "EMP001' OR '1'='1"

    with pytest.raises(ValueError, match="Invalid employee ID"):
        fetch_leave_summary(
            FakeConnection(),
            employee_id=malicious_id,
        )