"""Oracle: LRU cache with consistent recency on get and put (including updates)."""

from __future__ import annotations

from collections import OrderedDict


class LRUCache:
    __slots__ = ("_cap", "_data")

    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self._cap = capacity
        self._data: OrderedDict[int, int] = OrderedDict()

    @property
    def capacity(self) -> int:
        return self._cap

    def get(self, key: int) -> int:
        if key not in self._data:
            return -1
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key: int, value: int) -> None:
        if key in self._data:
            self._data[key] = value
            self._data.move_to_end(key)
            return

        if len(self._data) >= self._cap:
            self._data.popitem(last=False)
        self._data[key] = value
