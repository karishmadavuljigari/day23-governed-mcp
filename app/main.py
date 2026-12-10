
import json
import logging
import time

from mcp.server.mcpserver import MCPServer

from app.audit import audit_query
from app.authorization import authorize_query
from app.cache import UserScopedCache
from app.config import settings
from app.connectors.databricks_connector import (
    create_databricks_connection,
)
from app.connectors.databricks_connector import (
    fetch_leave_summary as fetch_databricks_leave_summary,
)
from app.connectors.snowflake_connector import (
    create_snowflake_connection,
    fetch_leave_summary,
)
from app.demo_identity import load_demo_user

logging.basicConfig(level=logging.INFO)

server = MCPServer(
    name="governed-data-mcp",
    instructions=(
        "Provides governed, read-only leave summary queries "
        "from Snowflake and Databricks. "
        "Only fixed query types are supported."
    ),
)

cache = UserScopedCache(
    ttl_seconds=settings.cache_ttl_seconds
)


@server.tool(
    name="get_leave_summary",
    description=(
        "Get the leave summary for the server-configured demo user "
        "from Snowflake. No employee ID or arbitrary SQL is accepted."
    ),
)
def get_leave_summary() -> str:
    user = load_demo_user()
    query_type = "own_leave_summary"
    started_at = time.perf_counter()

    try:
        authorize_query(user, query_type)

        parameters = {"source": "snowflake"}

        cached_result = cache.get(
            user.user_id,
            query_type,
            parameters,
        )

        if cached_result is not None:
            audit_query(
                user.user_id,
                query_type,
                "allowed",
                len(cached_result),
                duration_ms=(
                    time.perf_counter() - started_at
                ) * 1000,
            )

            return json.dumps({
                "source": "snowflake_user_cache",
                "data": cached_result,
            })

        connection = create_snowflake_connection()

        try:
            rows = fetch_leave_summary(
                connection,
                employee_id=user.user_id,
                max_rows=settings.max_rows,
                timeout_seconds=settings.query_timeout_seconds,
            )
        finally:
            connection.close()

        limited_result = [
            {
                "leave_type": row[1],
                "days_used": row[2],
                "days_remaining": row[3],
            }
            for row in rows
        ]

        cache.set(
            user.user_id,
            query_type,
            parameters,
            limited_result,
        )

        audit_query(
            user.user_id,
            query_type,
            "allowed",
            len(limited_result),
            duration_ms=(
                time.perf_counter() - started_at
            ) * 1000,
        )

        return json.dumps({
            "source": "snowflake",
            "data": limited_result,
        })

    except PermissionError:
        audit_query(
            user.user_id,
            query_type,
            "denied",
            duration_ms=(
                time.perf_counter() - started_at
            ) * 1000,
        )
        raise

    except Exception:
        audit_query(
            user.user_id,
            query_type,
            "error",
            duration_ms=(
                time.perf_counter() - started_at
            ) * 1000,
        )
        raise


@server.tool(
    name="get_leave_summary_databricks",
    description=(
        "Get the leave summary for the server-configured demo user "
        "from Databricks. No employee ID or arbitrary SQL is accepted."
    ),
)
def get_leave_summary_databricks() -> str:
    user = load_demo_user()
    query_type = "own_leave_summary"
    started_at = time.perf_counter()

    try:
        authorize_query(user, query_type)

        parameters = {"source": "databricks"}

        cached_result = cache.get(
            user.user_id,
            query_type,
            parameters,
        )

        if cached_result is not None:
            audit_query(
                user.user_id,
                query_type,
                "allowed",
                len(cached_result),
                duration_ms=(
                    time.perf_counter() - started_at
                ) * 1000,
            )

            return json.dumps({
                "source": "databricks_user_cache",
                "data": cached_result,
            })

        connection = create_databricks_connection()

        try:
            rows = fetch_databricks_leave_summary(
                connection,
                employee_id=user.user_id,
                max_rows=settings.max_rows,
                timeout_seconds=settings.query_timeout_seconds,
            )
        finally:
            connection.close()

        limited_result = [
            {
                "leave_type": row[1],
                "days_used": row[2],
                "days_remaining": row[3],
            }
            for row in rows
        ]

        cache.set(
            user.user_id,
            query_type,
            parameters,
            limited_result,
        )

        audit_query(
            user.user_id,
            query_type,
            "allowed",
            len(limited_result),
            duration_ms=(
                time.perf_counter() - started_at
            ) * 1000,
        )

        return json.dumps({
            "source": "databricks",
            "data": limited_result,
        })

    except PermissionError:
        audit_query(
            user.user_id,
            query_type,
            "denied",
            duration_ms=(
                time.perf_counter() - started_at
            ) * 1000,
        )
        raise

    except Exception:
        audit_query(
            user.user_id,
            query_type,
            "error",
            duration_ms=(
                time.perf_counter() - started_at
            ) * 1000,
        )
        raise


if __name__ == "__main__":
    server.run(transport="stdio")
