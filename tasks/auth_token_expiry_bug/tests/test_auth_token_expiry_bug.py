"""Behavior tests for TokenManager (exclusive expiry at ``expires_at``)."""

from __future__ import annotations


def test_basic_generation_and_count(TokenManager):
    m = TokenManager(100.0)
    m.generate("a", 0.0)
    m.generate("b", 10.0)
    assert m.count_unexpired(50.0) == 2
    assert m.count_unexpired(200.0) == 0


def test_tokens_become_uncounted_after_ttl_elapses(TokenManager):
    m = TokenManager(10.0)
    m.generate("x", 1000.0)
    assert m.count_unexpired(1009.0) == 1
    # Strictly after expiry instant (not exactly at boundary).
    assert m.count_unexpired(1010.0000001) == 0


def test_renew_extends_lifetime_while_valid(TokenManager):
    m = TokenManager(10.0)
    m.generate("k", 0.0)
    assert m.renew("k", 5.0) is True
    assert m.count_unexpired(14.0) == 1
    assert m.count_unexpired(16.0) == 0


def test_renew_unknown_token_is_rejected(TokenManager):
    m = TokenManager(5.0)
    assert m.renew("missing", 0.0) is False


def test_renew_rejected_after_full_ttl_without_touch(TokenManager):
    m = TokenManager(10.0)
    m.generate("z", 0.0)
    assert m.renew("z", 11.0) is False
    assert m.count_unexpired(11.0) == 0


def test_exclusive_expiry_instant_not_valid_and_not_counted(TokenManager):
    """At ``expires_at`` exactly, the token must be expired (strict inequality)."""
    m = TokenManager(10.0)
    m.generate("edge", 0.0)
    assert m.renew("edge", 10.0) is False
    assert m.count_unexpired(10.0) == 0


def test_multiple_tokens_mixed_clocks_and_boundaries(TokenManager):
    m = TokenManager(100.0)
    m.generate("p", 0.0)
    m.generate("q", 50.0)
    assert m.count_unexpired(99.0) == 2
    # First token hits expires_at exactly at 100.0; must not count as live.
    assert m.count_unexpired(100.0) == 1
    assert m.count_unexpired(149.0) == 1
    assert m.count_unexpired(150.0) == 0


def test_fractional_times_track_ttl_precisely(TokenManager):
    m = TokenManager(0.5)
    m.generate("f", 1.25)
    assert m.count_unexpired(1.749) == 1
    assert m.count_unexpired(1.75) == 0
