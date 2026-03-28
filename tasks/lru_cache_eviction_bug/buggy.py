"""
Least-recently-used cache with a fixed capacity.

Used in request coalescing and response memoization paths. On capacity overflow the
least recently used entry is discarded. Both ``get`` and ``put`` count as access
for ordering purposes in a correct implementation.
"""

from __future__ import annotations

from collections import OrderedDict


class LRUCache:
    """
    ``get(key)`` returns the value or ``-1`` if missing.
    ``put(key, value)`` inserts or overwrites; if at capacity, evicts LRU first.
    """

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
            return

        if len(self._data) >= self._cap:
            self._data.popitem(last=False)
        self._data[key] = value
