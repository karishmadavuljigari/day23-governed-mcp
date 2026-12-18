
import pytest

from app.config import load_config


def configure_required_settings(monkeypatch):
    monkeypatch.setenv("ENTRA_TENANT_ID", "test-tenant")
    monkeypatch.setenv("ENTRA_API_AUDIENCE", "test-audience")
    monkeypatch.setenv("ENTRA_EMPLOYEE_OBJECT_ID", "employee-id")
    monkeypatch.setenv("ENTRA_ADMIN_OBJECT_ID", "admin-id")
    monkeypatch.setenv(
        "MCP_RESOURCE_SERVER_URL",
        "http://127.0.0.1:8002",
    )


def test_cache_capacity_defaults_to_1000(monkeypatch):
    configure_required_settings(monkeypatch)
    monkeypatch.delenv("CACHE_MAX_ENTRIES", raising=False)

    config = load_config()

    assert config.cache_max_entries == 1000


def test_cache_capacity_accepts_valid_value(monkeypatch):
    configure_required_settings(monkeypatch)
    monkeypatch.setenv("CACHE_MAX_ENTRIES", "250")

    config = load_config()

    assert config.cache_max_entries == 250


@pytest.mark.parametrize("invalid_value", ["0", "1001", "-1", "abc"])
def test_cache_capacity_rejects_invalid_values(
    monkeypatch,
    invalid_value,
):
    configure_required_settings(monkeypatch)
    monkeypatch.setenv("CACHE_MAX_ENTRIES", invalid_value)

    with pytest.raises(ValueError):
        load_config()
