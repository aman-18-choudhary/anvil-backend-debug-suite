"""
Offset cursor pagination for stable, ordered item lists.

Typical use: API query params ``?cursor=<opaque>&limit=<n>`` where the cursor is
the zero-based index of the first row to return on this page. ``None`` means
the first page.
"""

from __future__ import annotations

import re

_CURSOR_RE = re.compile(r"^\s*(\d+)\s*$")


def _parse_cursor(raw: str | None) -> int:
    if raw is None:
        return 0
    m = _CURSOR_RE.match(raw)
    if not m:
        raise ValueError("cursor must be a non-negative integer string")
    return int(m.group(1))


def _format_cursor(index: int) -> str:
    if index < 0:
        raise ValueError("cursor index must be non-negative")
    return str(index)


def paginate(items: list[str], cursor: str | None, limit: int) -> tuple[list[str], str | None]:
    """
    Return ``(page, next_cursor)`` where ``page`` has at most ``limit`` items.

    ``next_cursor`` is the starting index for the following page, or ``None``
    when the result set is exhausted.
    """
    if limit < 1:
        raise ValueError("limit must be at least 1")

    start = _parse_cursor(cursor)
    n = len(items)
    if start >= n:
        return [], None
    if start < 0:
        raise ValueError("invalid cursor")

    end = min(start + limit, n)
    page = items[start:end]

    next_cursor: str | None = None
    if end < n:
        # Next page begins at the first index after this slice (exclusive end).
        # Emit opaque cursor token for clients to pass back unchanged.
        next_cursor = _format_cursor(end + 1)

    return page, next_cursor
