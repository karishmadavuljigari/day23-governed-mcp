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

def test_cache_never_exceeds_max_entries():
    cache = UserScopedCache(max_entries=2)

    cache.set("EMP001", "own_leave_summary", {}, "first")
    cache.set("EMP002", "own_leave_summary", {}, "second")
    cache.set("EMP003", "own_leave_summary", {}, "third")

    assert len(cache._store) == 2

    assert cache.get("EMP001", "own_leave_summary", {}) is None
    assert cache.get("EMP002", "own_leave_summary", {}) == "second"
    assert cache.get("EMP003", "own_leave_summary", {}) == "third"


def test_cache_rejects_invalid_capacity():
    import pytest

    with pytest.raises(ValueError):
        UserScopedCache(max_entries=0)

def test_expired_entry_is_removed_on_lookup(monkeypatch):
    import app.cache as cache_module

    current_time = [100.0]
    monkeypatch.setattr(
        cache_module.time,
        "time",
        lambda: current_time[0],
    )

    cache = UserScopedCache(ttl_seconds=5)

    cache.set(
        "EMP001",
        "own_leave_summary",
        {},
        "private data",
    )

    current_time[0] = 106.0

    assert cache.get(
        "EMP001",
        "own_leave_summary",
        {},
    ) is None

    assert len(cache._store) == 0


def test_cache_rejects_invalid_ttl():
    import pytest

    with pytest.raises(ValueError):
        UserScopedCache(ttl_seconds=0)
