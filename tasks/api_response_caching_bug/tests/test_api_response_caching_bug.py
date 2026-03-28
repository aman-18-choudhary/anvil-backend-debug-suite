"""Behavior tests for ApiResponseCache.get_data."""

from __future__ import annotations


def test_integer_cache_hits_do_not_require_defensive_copies(ApiResponseCache):
    """Decoy: immutable scalars look fine even if the cache shares references."""
    c = ApiResponseCache()
    assert c.get_data("n", lambda: 7) == 7
    assert c.get_data("n", lambda: 999) == 7


def test_basic_caching_returns_same_payload(ApiResponseCache):
    c = ApiResponseCache()
    calls = {"n": 0}

    def fetch():
        calls["n"] += 1
        return 42

    assert c.get_data("k", fetch) == 42
    assert c.get_data("k", fetch) == 42
    assert calls["n"] == 1


def test_fetch_invoked_once_per_key(ApiResponseCache):
    c = ApiResponseCache()
    seen: list[str] = []

    def make_fetch(name: str):
        def f():
            seen.append(name)
            return name

        return f

    c.get_data("a", make_fetch("A"))
    c.get_data("a", make_fetch("should-not-run"))
    c.get_data("b", make_fetch("B"))
    assert seen == ["A", "B"]


def test_multiple_keys_independent(ApiResponseCache):
    c = ApiResponseCache()
    assert c.get_data("x", lambda: 1) == 1
    assert c.get_data("y", lambda: 2) == 2
    assert c.get_data("x", lambda: 99) == 1


def test_mutating_returned_dict_does_not_change_cache(ApiResponseCache):
    c = ApiResponseCache()

    def fetch():
        return {"version": 1}

    a = c.get_data("cfg", fetch)
    a["version"] = 999
    b = c.get_data("cfg", lambda: {"version": 2})
    assert b["version"] == 1


def test_repeated_reads_return_consistent_value(ApiResponseCache):
    c = ApiResponseCache()
    v1 = c.get_data("hot", lambda: {"n": 0})
    v2 = c.get_data("hot", lambda: {"n": 1})
    assert v1 == v2
    assert v1 is not v2


def test_different_keys_can_have_structurally_similar_values(ApiResponseCache):
    c = ApiResponseCache()
    assert c.get_data("k1", lambda: {"x": 1}) == {"x": 1}
    assert c.get_data("k2", lambda: {"x": 1}) == {"x": 1}
