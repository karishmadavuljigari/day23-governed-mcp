from unittest.mock import MagicMock, call

import pytest

from app.connectors.databricks_connector import (
    LEAVE_SUMMARY_SQL,
    fetch_leave_summary,
)


def test_databricks_uses_bound_parameters_and_timeout():
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.fetchmany.return_value = [("EMP001", "sick", 2, 8)]

    result = fetch_leave_summary(
        connection,
        "EMP001",
        max_rows=50,
        timeout_seconds=15,
    )

    assert cursor.execute.call_args_list == [
        call("SET STATEMENT_TIMEOUT = 15"),
        call(LEAVE_SUMMARY_SQL, ["EMP001", 50]),
    ]

    assert result == [("EMP001", "sick", 2, 8)]
    cursor.close.assert_called_once()
def test_databricks_rejects_injection_attempt():
    connection = MagicMock()

    with pytest.raises(ValueError):
        fetch_leave_summary(
            connection,
            "EMP001' OR '1'='1",
        )

    connection.cursor.assert_not_called()


def test_databricks_rejects_excessive_row_limit():
    connection = MagicMock()

    with pytest.raises(ValueError):
        fetch_leave_summary(
            connection,
            "EMP001",
            max_rows=1000,
        )

    connection.cursor.assert_not_called()

def test_databricks_rejects_excessive_timeout():
    connection = MagicMock()

    with pytest.raises(ValueError):
        fetch_leave_summary(
            connection,
            "EMP001",
            timeout_seconds=60,
        )

    connection.cursor.assert_not_called()