"""Behavior tests for LRUCache."""

from __future__ import annotations


def test_basic_put_and_get_without_eviction(LRUCache):
    c = LRUCache(10)
    c.put(1, 100)
    c.put(2, 200)
    assert c.get(1) == 100
    assert c.get(2) == 200
    assert c.get(99) == -1


def test_eviction_drops_oldest_insert_when_at_capacity(LRUCache):
    c = LRUCache(2)
    c.put(1, 10)
    c.put(2, 20)
    c.put(3, 30)
    assert c.get(1) == -1
    assert c.get(2) == 20
    assert c.get(3) == 30


def test_get_moves_key_to_mru_before_eviction(LRUCache):
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1
    c.put(3, 3)
    assert c.get(1) == 1
    assert c.get(2) == -1
    assert c.get(3) == 3


def test_overwrite_without_overflow_keeps_value(LRUCache):
    c = LRUCache(5)
    c.put(7, 1)
    c.put(7, 2)
    assert c.get(7) == 2


def test_capacity_one_behaves_like_single_slot(LRUCache):
    c = LRUCache(1)
    c.put(10, 1000)
    assert c.get(10) == 1000
    c.put(20, 2000)
    assert c.get(10) == -1
    assert c.get(20) == 2000


def test_put_update_should_refresh_lru_before_next_eviction(LRUCache):
    """
    After overwriting an existing key, that key must become most-recently-used
    so the *other* key is evicted on the next overflow.
    """
    c = LRUCache(2)
    c.put(1, 10)
    c.put(2, 20)
    c.put(1, 11)
    c.put(3, 30)
    assert c.get(1) == 11
    assert c.get(2) == -1
    assert c.get(3) == 30


def test_tricky_interleaved_touch_put_and_evict(LRUCache):
    c = LRUCache(3)
    c.put(1, 1)
    c.put(2, 2)
    c.put(3, 3)
    assert c.get(1) == 1
    c.put(2, 22)
    c.put(4, 4)
    assert c.get(3) == -1
    assert sorted((c.get(1), c.get(2), c.get(4))) == [1, 4, 22]


def test_sequence_touch_all_then_evict_one(LRUCache):
    c = LRUCache(3)
    for k in (1, 2, 3):
        c.put(k, k * 10)
    assert c.get(1) == 10
    assert c.get(2) == 20
    assert c.get(3) == 30
    c.put(4, 40)
    assert c.get(1) == -1
    assert c.get(2) == 20
    assert c.get(3) == 30
    assert c.get(4) == 40
