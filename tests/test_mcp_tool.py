
import asyncio
import json

from app.authorization import UserContext
from app.main import (
    get_leave_summary,
    get_leave_summary_databricks,
    server,
)


def test_mcp_tool_is_registered():
    tools = asyncio.run(server.list_tools())

    tool_names = [tool.name for tool in tools]

    assert "get_leave_summary" in tool_names

def test_databricks_mcp_tool_is_registered():
    tools = asyncio.run(server.list_tools())

    tool_names = [tool.name for tool in tools]

    assert "get_leave_summary_databricks" in tool_names


def test_mcp_tool_has_no_user_supplied_arguments():
    tools = asyncio.run(server.list_tools())

    tool = next(
        tool for tool in tools
        if tool.name == "get_leave_summary"
    )

    assert tool.input_schema["properties"] == {}


def test_leave_summary_returns_snowflake_data(monkeypatch):
    class FakeConnection:
        closed = False

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: UserContext(user_id="EMP001", role="employee"),
    )

    expected_rows = [
        ("EMP001", "EARNED", 4, 16),
        ("EMP001", "SICK", 2, 8),
    ]

    # Prevent a real Snowflake connection.
    monkeypatch.setattr(
        "app.main.create_snowflake_connection",
        lambda: fake_connection,
    )

    # Return predictable test rows.
    monkeypatch.setattr(
        "app.main.fetch_leave_summary",
        lambda *args, **kwargs: expected_rows,
    )

    # Force a cache miss and avoid changing the real cache.
    monkeypatch.setattr(
        "app.main.cache.get",
        lambda *args, **kwargs: None,
    )
    monkeypatch.setattr(
        "app.main.cache.set",
        lambda *args, **kwargs: None,
    )

    result = json.loads(get_leave_summary())

    assert result["source"] == "snowflake"
    assert len(result["data"]) == 2

    assert result["data"][0] == {
        "leave_type": "EARNED",
        "days_used": 4,
        "days_remaining": 16,
    }

    assert result["data"][1] == {
        "leave_type": "SICK",
        "days_used": 2,
        "days_remaining": 8,
    }

    assert fake_connection.closed is True


def test_unauthorized_user_is_blocked_before_snowflake(monkeypatch):
    unauthorized_user = UserContext(
        user_id="EMP999",
        role="unknown",
    )

    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: unauthorized_user,
    )

    def should_not_connect():
        raise AssertionError(
            "Snowflake must not be contacted for an unauthorized user"
        )

    monkeypatch.setattr(
        "app.main.create_snowflake_connection",
        should_not_connect,
    )

    import pytest

    with pytest.raises(PermissionError):
        get_leave_summary()

def test_databricks_leave_summary_returns_data(monkeypatch):
    class FakeConnection:
        closed = False

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: UserContext(user_id="EMP001", role="employee"),
    )

    expected_rows = [
        ("EMP001", "EARNED", 4, 16),
        ("EMP001", "SICK", 2, 8),
    ]

    monkeypatch.setattr(
        "app.main.create_databricks_connection",
        lambda: fake_connection,
    )

    monkeypatch.setattr(
        "app.main.fetch_databricks_leave_summary",
        lambda *args, **kwargs: expected_rows,
    )

    monkeypatch.setattr(
        "app.main.cache.get",
        lambda *args, **kwargs: None,
    )

    monkeypatch.setattr(
        "app.main.cache.set",
        lambda *args, **kwargs: None,
    )

    result = json.loads(get_leave_summary_databricks())

    assert result["source"] == "databricks"
    assert len(result["data"]) == 2

    assert result["data"][0] == {
        "leave_type": "EARNED",
        "days_used": 4,
        "days_remaining": 16,
    }

    assert result["data"][1] == {
        "leave_type": "SICK",
        "days_used": 2,
        "days_remaining": 8,
    }

    assert fake_connection.closed is True

def test_unauthorized_user_is_blocked_before_databricks(monkeypatch):
    unauthorized_user = UserContext(
        user_id="EMP999",
        role="unknown",
    )

    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: unauthorized_user,
    )

    def should_not_connect():
        raise AssertionError(
            "Databricks must not be contacted for an unauthorized user"
        )

    monkeypatch.setattr(
        "app.main.create_databricks_connection",
        should_not_connect,
    )

    import pytest

    with pytest.raises(PermissionError):
        get_leave_summary_databricks()

def test_mcp_tool_descriptions_identify_authenticated_user():
    tools = asyncio.run(server.list_tools())

    descriptions = {
        tool.name: tool.description
        for tool in tools
    }

    for tool_name in (
        "get_leave_summary",
        "get_leave_summary_databricks",
    ):
        assert "authenticated Entra user" in descriptions[tool_name]
        assert "server-configured demo user" not in descriptions[tool_name]
        assert "arbitrary SQL" in descriptions[tool_name]



def test_snowflake_response_excludes_unexpected_database_columns(monkeypatch):
    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: UserContext(user_id="EMP001", role="employee"),
    )

    class FakeConnection:
        def close(self):
            pass

    monkeypatch.setattr(
        "app.main.create_snowflake_connection",
        lambda: FakeConnection(),
    )
    monkeypatch.setattr(
        "app.main.fetch_leave_summary",
        lambda *args, **kwargs: [
            ("EMP001", "EARNED", 4, 16, "unexpected-secret-column"),
        ],
    )
    monkeypatch.setattr("app.main.cache.get", lambda *args, **kwargs: None)
    monkeypatch.setattr("app.main.cache.set", lambda *args, **kwargs: None)

    result = json.loads(get_leave_summary())

    assert result["data"][0] == {
        "leave_type": "EARNED",
        "days_used": 4,
        "days_remaining": 16,
    }
    assert "unexpected-secret-column" not in json.dumps(result)

def test_databricks_response_excludes_unexpected_database_columns(monkeypatch):
    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: UserContext(user_id="EMP001", role="employee"),
    )

    class FakeConnection:
        def close(self):
            pass

    monkeypatch.setattr(
        "app.main.create_databricks_connection",
        lambda: FakeConnection(),
    )
    monkeypatch.setattr(
        "app.main.fetch_databricks_leave_summary",
        lambda *args, **kwargs: [
            ("EMP001", "EARNED", 4, 16, "unexpected-secret-column"),
        ],
    )
    monkeypatch.setattr("app.main.cache.get", lambda *args, **kwargs: None)
    monkeypatch.setattr("app.main.cache.set", lambda *args, **kwargs: None)

    result = json.loads(get_leave_summary_databricks())

    assert result["data"][0] == {
        "leave_type": "EARNED",
        "days_used": 4,
        "days_remaining": 16,
    }
    assert "unexpected-secret-column" not in json.dumps(result)

def test_global_kill_switch_blocks_snowflake_before_connection(
    monkeypatch,
):
    import pytest

    monkeypatch.setenv("GLOBAL_KILL_SWITCH", "true")

    monkeypatch.setattr(
        "app.main.get_authenticated_user",
        lambda: UserContext(user_id="EMP001", role="employee"),
    )

    def should_not_connect():
        raise AssertionError(
            "Snowflake must not connect when kill switch is enabled"
        )

    monkeypatch.setattr(
        "app.main.create_snowflake_connection",
        should_not_connect,
    )

    with pytest.raises(
        Exception,
        match="globally disabled",
    ):
        get_leave_summary()