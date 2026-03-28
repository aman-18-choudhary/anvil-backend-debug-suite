"""
Lightweight memoization for expensive API fetches (JSON payloads, config blobs).

``get_data`` is synchronous; ``fetch_function`` must be callable with no
arguments and should return the payload to cache under ``key``.

Returned objects are the same instances stored for a hit so callers avoid extra
allocations on hot keys (strings and numbers remain safe to share).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


class ApiResponseCache:
    __slots__ = ("_store",)

    def __init__(self) -> None:
        self._store: dict[str, Any] = {}

    def get_data(self, key: str, fetch_function: Callable[[], Any]) -> Any:
        if not key:
            raise ValueError("key must be non-empty")
        if key in self._store:
            return self._store[key]
        value = fetch_function()
        self._store[key] = value
        return value
