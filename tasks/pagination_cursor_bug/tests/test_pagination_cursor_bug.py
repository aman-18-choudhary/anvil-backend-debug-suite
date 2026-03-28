"""Behavior tests for offset cursor pagination."""

from __future__ import annotations


def _collect_all(items: list[str], paginate, limit: int) -> list[str]:
    out: list[str] = []
    cursor = None
    while True:
        page, next_c = paginate(items, cursor, limit)
        out.extend(page)
        if next_c is None:
            break
        cursor = next_c
    return out


def test_basic_first_page_returns_prefix_and_optional_next(paginate):
    items = [f"row-{i}" for i in range(24)]
    page, next_c = paginate(items, None, 6)
    assert page == items[:6]
    assert next_c is not None


def test_multiple_pages_cover_sequence_in_order(paginate):
    items = [f"k-{i:03d}" for i in range(19)]
    limit = 5
    p1, c1 = paginate(items, None, limit)
    p2, c2 = paginate(items, c1, limit)
    p3, c3 = paginate(items, c2, limit)
    p4, c4 = paginate(items, c3, limit)
    assert p1 == items[0:5]
    assert p2 == items[5:10]
    assert p3 == items[10:15]
    assert p4 == items[15:19]
    assert c4 is None


def test_full_traversal_has_no_duplicate_ids(paginate):
    items = [f"id:{i}" for i in range(31)]
    gathered = _collect_all(items, paginate, 7)
    assert len(gathered) == len(set(gathered))


def test_full_traversal_has_no_missing_ids(paginate):
    items = [f"id:{i}" for i in range(31)]
    gathered = _collect_all(items, paginate, 7)
    assert gathered == items


def test_last_short_page_has_no_next_cursor(paginate):
    items = ["alpha", "beta", "gamma", "delta"]
    page, next_c = paginate(items, None, 10)
    assert page == items
    assert next_c is None


def test_limit_one_walks_each_item_exactly_once(paginate):
    items = ["m", "n", "o", "p", "q"]
    seq: list[str] = []
    cur = None
    for _ in range(20):
        page, nxt = paginate(items, cur, 1)
        seq.extend(page)
        if nxt is None:
            break
        cur = nxt
    assert seq == items


def test_cursor_past_end_returns_empty(paginate):
    items = ["a", "b"]
    page, next_c = paginate(items, "2", 5)
    assert page == []
    assert next_c is None


def test_whitespace_in_cursor_is_accepted(paginate):
    # Two full pages exactly cover the list (limit 4, 8 items).
    items = [str(i) for i in range(8)]
    p1, c1 = paginate(items, None, 4)
    p2, _ = paginate(items, f"  {c1.strip()}  ", 4)
    assert p1 + p2 == items
