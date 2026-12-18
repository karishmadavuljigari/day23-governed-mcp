
import time
from typing import Any


class UserScopedCache:
    def __init__(
        self,
        ttl_seconds: int = 60,
        max_entries: int = 1000,
    ):
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")

        if max_entries <= 0:
            raise ValueError("max_entries must be positive")

        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._store: dict[str, tuple[float, Any]] = {}

    def _make_key(
        self,
        user_id: str,
        query_type: str,
        parameters: dict,
    ) -> str:
        return f"{user_id}:{query_type}:{sorted(parameters.items())}"

    def _remove_expired(self) -> None:
        now = time.time()
        expired_keys = [
            key
            for key, (expires_at, _) in self._store.items()
            if now >= expires_at
        ]

        for key in expired_keys:
            del self._store[key]

    def get(
        self,
        user_id: str,
        query_type: str,
        parameters: dict,
    ):
        key = self._make_key(user_id, query_type, parameters)
        entry = self._store.get(key)

        if entry is None:
            return None

        expires_at, value = entry

        if time.time() >= expires_at:
            del self._store[key]
            return None

        return value

    def set(
        self,
        user_id: str,
        query_type: str,
        parameters: dict,
        value: Any,
    ) -> None:
        self._remove_expired()
        key = self._make_key(user_id, query_type, parameters)

        if key not in self._store and len(self._store) >= self.max_entries:
            earliest_expiring_key = min(
                self._store,
                key=lambda item: self._store[item][0],
            )
            del self._store[earliest_expiring_key]

        expires_at = time.time() + self.ttl_seconds
        self._store[key] = (expires_at, value)
