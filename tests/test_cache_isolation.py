from app.cache import UserScopedCache


def test_cache_isolated_between_users():
    cache = UserScopedCache()

    cache.set(
        "EMP001",
        "own_leave_summary",
        {},
        "EMP001 private data",
    )

    assert cache.get(
        "EMP001",
        "own_leave_summary",
        {},
    ) == "EMP001 private data"

    assert cache.get(
        "EMP002",
        "own_leave_summary",
        {},
    ) is None


def test_cache_separates_query_parameters():
    cache = UserScopedCache()

    cache.set(
        "EMP001",
        "own_leave_summary",
        {"month": "2026-11"},
        "November data",
    )

    assert cache.get(
        "EMP001",
        "own_leave_summary",
        {"month": "2026-12"},
    ) is None


def test_expired_entries_are_removed_when_new_entry_is_written(monkeypatch):
    import app.cache as cache_module

    current_time = [100.0]
    monkeypatch.setattr(cache_module.time, "time", lambda: current_time[0])
    cache = UserScopedCache(ttl_seconds=5)

    cache.set("EMP001", "own_leave_summary", {}, "old data")
    assert len(cache._store) == 1

    current_time[0] = 106.0
    cache.set("EMP002", "own_leave_summary", {}, "new data")

    assert len(cache._store) == 1
    assert cache.get("EMP001", "own_leave_summary", {}) is None
    assert cache.get("EMP002", "own_leave_summary", {}) == "new data"
