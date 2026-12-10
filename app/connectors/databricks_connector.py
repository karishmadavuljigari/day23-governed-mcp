
import os

import requests
from databricks import sql
from dotenv import load_dotenv

load_dotenv()

LEAVE_SUMMARY_SQL = """
SELECT EMPLOYEE_ID, LEAVE_TYPE, DAYS_USED, DAYS_REMAINING
FROM workspace.day23_hr.leave_summary
WHERE EMPLOYEE_ID = ?
LIMIT ?
"""


def create_databricks_connection():
    """Connect using restricted-query OAuth M2M authentication."""

    required = {
        "DATABRICKS_SERVER_HOSTNAME": os.getenv(
            "DATABRICKS_SERVER_HOSTNAME"
        ),
        "DATABRICKS_HTTP_PATH": os.getenv("DATABRICKS_HTTP_PATH"),
        "DATABRICKS_CLIENT_ID": os.getenv("DATABRICKS_CLIENT_ID"),
        "DATABRICKS_CLIENT_SECRET": os.getenv(
            "DATABRICKS_CLIENT_SECRET"
        ),
    }

    missing = [name for name, value in required.items() if not value]

    if missing:
        raise ValueError(
            "Missing Databricks configuration: " + ", ".join(missing)
        )

    hostname = required["DATABRICKS_SERVER_HOSTNAME"]

    def credential_provider():
        token_url = f"https://{hostname}/oidc/v1/token"

        response = requests.post(
            token_url,
            auth=(
                required["DATABRICKS_CLIENT_ID"],
                required["DATABRICKS_CLIENT_SECRET"],
            ),
            data={
                "grant_type": "client_credentials",
                "scope": "sql:restricted-query",
            },
            timeout=20,
        )
        response.raise_for_status()

        access_token = response.json()["access_token"]

        return lambda: {
            "Authorization": f"Bearer {access_token}"
        }

    return sql.connect(
        server_hostname=hostname,
        http_path=required["DATABRICKS_HTTP_PATH"],
        credentials_provider=credential_provider,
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
            f"SET STATEMENT_TIMEOUT = {timeout_seconds}"
        )

        cursor.execute(
            LEAVE_SUMMARY_SQL,
            [employee_id, max_rows],
        )

        return cursor.fetchmany(max_rows)

    finally:
        cursor.close()
