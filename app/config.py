
import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load settings from the project's .env file.
load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    app_env: str
    max_rows: int
    query_timeout_seconds: int
    login_timeout_seconds: int
    cache_ttl_seconds: int
    cache_max_entries: int
    entra_tenant_id: str
    entra_api_audience: str
    entra_employee_object_id: str
    entra_admin_object_id: str
    mcp_resource_server_url: str


def read_positive_integer(name: str, default: int, maximum: int) -> int:
    """Read an integer environment variable and validate its range."""

    raw_value = os.getenv(name, str(default))

    try:
        value = int(raw_value)
    except ValueError:
        raise ValueError(f"{name} must be an integer")

    if value < 1 or value > maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}")

    return value


def read_required_string(name: str) -> str:
    """Read a required non-empty environment variable."""

    value = os.getenv(name, "").strip()

    if not value:
        raise ValueError(f"{name} must be configured")

    return value


def load_config() -> AppConfig:
    """Load and validate application configuration."""

    return AppConfig(
        app_env=os.getenv("APP_ENV", "development"),
        max_rows=read_positive_integer("MAX_ROWS", 100, 100),
        query_timeout_seconds=read_positive_integer(
            "QUERY_TIMEOUT_SECONDS", 10, 30
        ),
        login_timeout_seconds=read_positive_integer(
            "LOGIN_TIMEOUT_SECONDS", 10, 30
        ),
        cache_ttl_seconds=read_positive_integer(
            "CACHE_TTL_SECONDS", 60, 300
        ),
        cache_max_entries=read_positive_integer(
            "CACHE_MAX_ENTRIES", 1000, 1000
        ),
        entra_tenant_id=read_required_string("ENTRA_TENANT_ID"),
        entra_api_audience=read_required_string("ENTRA_API_AUDIENCE"),
        entra_employee_object_id=read_required_string(
            "ENTRA_EMPLOYEE_OBJECT_ID"
        ),
        entra_admin_object_id=read_required_string(
            "ENTRA_ADMIN_OBJECT_ID"
        ),
        mcp_resource_server_url=read_required_string(
            "MCP_RESOURCE_SERVER_URL"
        ),
    )


# Shared application configuration.
settings = load_config()
