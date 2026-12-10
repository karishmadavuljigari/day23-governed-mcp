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