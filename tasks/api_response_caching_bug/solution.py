"""Oracle: isolate cached mutable payloads from caller mutations via deep copies."""

from __future__ import annotations

import copy
from collections.abc import Callable
from typing import Any


class ApiResponseCache:
    __slots__ = ("_store",)

    def __init__(self) -> None:
        self._store: dict[str, Any] = {}

    def _snapshot(self, value: Any) -> Any:
        if isinstance(value, (dict, list)):
            return copy.deepcopy(value)
        return value

    def get_data(self, key: str, fetch_function: Callable[[], Any]) -> Any:
        if not key:
            raise ValueError("key must be non-empty")
        if key in self._store:
            return self._snapshot(self._store[key])
        value = fetch_function()
        self._store[key] = self._snapshot(value)
        return self._snapshot(value)
