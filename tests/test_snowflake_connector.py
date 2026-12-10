from unittest.mock import MagicMock

import pytest

from app.connectors.snowflake_connector import (
    LEAVE_SUMMARY_SQL,
    fetch_leave_summary,
)


def test_snowflake_uses_bound_parameters():
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.fetchmany.return_value = [("EMP001", "sick", 2, 8)]

    result = fetch_leave_summary(
        connection,
        "EMP001",
        max_rows=50,
    )

    cursor.execute.assert_called_once_with(
        LEAVE_SUMMARY_SQL,
        ("EMP001", 50),
        timeout=10,
    )
    assert result == [("EMP001", "sick", 2, 8)]
    cursor.close.assert_called_once()


def test_snowflake_rejects_injection_attempt():
    connection = MagicMock()

    with pytest.raises(ValueError):
        fetch_leave_summary(
            connection,
            "EMP001' OR '1'='1",
        )

    connection.cursor.assert_not_called()


def test_snowflake_rejects_excessive_row_limit():
    connection = MagicMock()

    with pytest.raises(ValueError):
        fetch_leave_summary(
            connection,
            "EMP001",
            max_rows=1000,
        )

    connection.cursor.assert_not_called()