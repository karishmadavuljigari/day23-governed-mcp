import json
import logging
import time

from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse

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
from app.entra_auth import EntraTokenVerifier
from app.entra_identity import get_authenticated_user
from app.security import (
    CircuitBreaker,
    RequestQuota,
    SecurityError,
    check_kill_switch,
    validate_leave_summary_output,
)

logging.basicConfig(level=logging.INFO)


server = MCPServer(
    name="governed-data-mcp",
    instructions=(
        "Provides governed, read-only leave summary queries "
        "from Snowflake and Databricks. "
        "Only fixed query types are supported."
    ),
    token_verifier=EntraTokenVerifier(),
    auth=AuthSettings(
        issuer_url=(
            f"https://sts.windows.net/{settings.entra_tenant_id}/"
        ),
        required_scopes=["access_as_user"],
        resource_server_url=settings.mcp_resource_server_url,
        validate_token_resource=False,
    ),
)


# Day 32: Kubernetes health-check endpoints.
@server.custom_route(
    "/health/live",
    methods=["GET"],
    include_in_schema=False,
)
async def liveness_check(request: Request) -> JSONResponse:
    return JSONResponse({"status": "alive"})


@server.custom_route(
    "/health/ready",
    methods=["GET"],
    include_in_schema=False,
)
async def readiness_check(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ready"})


cache = UserScopedCache(
    ttl_seconds=settings.cache_ttl_seconds,
    max_entries=settings.cache_max_entries,
)

# Day 29: shared security controls.
request_quota = RequestQuota(limit=10, window_seconds=60)

snowflake_breaker = CircuitBreaker(
    failure_limit=3,
    reset_seconds=30,
)

databricks_breaker = CircuitBreaker(
    failure_limit=3,
    reset_seconds=30,
)


@server.tool(
    name="get_leave_summary",
    description=(
        "Get the leave summary for the authenticated Entra user "
        "from Snowflake. No employee ID or arbitrary SQL is accepted."
    ),
)
def get_leave_summary() -> str:
    user = get_authenticated_user()
    query_type = "own_leave_summary"
    started_at = time.perf_counter()

    try:
        check_kill_switch()
        request_quota.check(user.user_id)
        snowflake_breaker.check()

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

        try:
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

        except Exception:
            snowflake_breaker.record_failure()
            raise
        else:
            snowflake_breaker.record_success()

        limited_result = validate_leave_summary_output(rows)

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

    except (SecurityError, PermissionError):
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
        "Get the leave summary for the authenticated Entra user "
        "from Databricks. No employee ID or arbitrary SQL is accepted."
    ),
)
def get_leave_summary_databricks() -> str:
    user = get_authenticated_user()
    query_type = "own_leave_summary"
    started_at = time.perf_counter()

    try:
        check_kill_switch()
        request_quota.check(user.user_id)
        databricks_breaker.check()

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

        try:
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

        except Exception:
            databricks_breaker.record_failure()
            raise
        else:
            databricks_breaker.record_success()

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

    except (SecurityError, PermissionError):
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
    server.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8002,
        streamable_http_path="/mcp",
    )
