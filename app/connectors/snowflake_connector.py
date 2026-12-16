import os

import snowflake.connector
from dotenv import load_dotenv

from app.config import settings

load_dotenv()

LEAVE_SUMMARY_SQL = """
SELECT EMPLOYEE_ID, LEAVE_TYPE, DAYS_USED, DAYS_REMAINING
FROM LEAVE_SUMMARY
WHERE EMPLOYEE_ID = ?
LIMIT ?
"""


def create_snowflake_connection():
    """Connect using the read-only Snowflake service identity."""

    required = {
        "account": os.getenv("SNOWFLAKE_ACCOUNT"),
        "user": os.getenv("SNOWFLAKE_USER"),
        "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
        "database": os.getenv("SNOWFLAKE_DATABASE"),
        "schema": os.getenv("SNOWFLAKE_SCHEMA"),
        "role": os.getenv("SNOWFLAKE_ROLE"),
        "private_key_file": os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH"),
    }

    missing = [name for name, value in required.items() if not value]

    if missing:
        raise ValueError(
            "Missing Snowflake configuration: " + ", ".join(missing)
        )

    return snowflake.connector.connect(
        **required,
        authenticator="SNOWFLAKE_JWT",
        paramstyle="qmark",
        query_timeout=10,
        login_timeout=settings.login_timeout_seconds,
    )


def fetch_leave_summary(
    connection,
    employee_id: str,
    max_rows: int = 100,
    timeout_seconds: int = 10,
):
    """Fetch only the specified employee's leave summary."""

    if not employee_id or not employee_id.isalnum():
        raise ValueError("Invalid employee ID")

    if not 1 <= max_rows <= 100:
        raise ValueError("max_rows must be between 1 and 100")

    if not 1 <= timeout_seconds <= 30:
        raise ValueError("timeout_seconds must be between 1 and 30")

    cursor = connection.cursor()

    try:
        cursor.execute(
            LEAVE_SUMMARY_SQL,
            (employee_id, max_rows),
            timeout=timeout_seconds,
        )

        return cursor.fetchmany(max_rows)

    finally:
        cursor.close()