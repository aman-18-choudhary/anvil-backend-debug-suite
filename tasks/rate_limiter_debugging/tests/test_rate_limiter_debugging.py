"""
Behavior tests for RateLimiter (written against the specified contract).

These tests expect correct sliding-window semantics: a timestamp at the
left boundary ``now - window_seconds`` still counts as inside the window.
Integer times avoid floating-point noise at edges.
"""

from __future__ import annotations

import pytest


def test_burst_respects_limit_then_blocks(RateLimiter):
    lim = RateLimiter(limit=3, window_seconds=100)
    assert [lim.allow("u1", t) for t in (0, 1, 2)] == [True, True, True]
    assert lim.allow("u1", 3) is False


def test_separate_users_have_independent_budgets(RateLimiter):
    lim = RateLimiter(limit=1, window_seconds=50)
    assert lim.allow("alice", 10) is True
    assert lim.allow("bob", 10) is True
    assert lim.allow("alice", 11) is False
    assert lim.allow("bob", 11) is False


def test_after_full_window_idle_fresh_burst_is_allowed(RateLimiter):
    lim = RateLimiter(limit=2, window_seconds=10)
    assert lim.allow("x", 0) is True
    assert lim.allow("x", 1) is True
    assert lim.allow("x", 2) is False
    # Previous window fully elapsed; new burst should start clean.
    assert lim.allow("x", 20) is True
    assert lim.allow("x", 21) is True
    assert lim.allow("x", 22) is False


def test_left_boundary_timestamp_still_counts_toward_limit(RateLimiter):
    """
    With window 10, requests at t=0 and t=9 are both inside [0, 10] at now=10.
    A third attempt at now=10 must still be denied.
    """
    lim = RateLimiter(limit=2, window_seconds=10)
    assert lim.allow("edge", 0) is True
    assert lim.allow("edge", 9) is True
    assert lim.allow("edge", 10) is False


def test_window_slide_keeps_earliest_event_until_strictly_before_cutoff(RateLimiter):
    """
    At now == window_seconds, the request at t=0 is still on the closed window
    edge [now - W, now]. A third attempt must not succeed just because the clock
    crossed that boundary; once the oldest event ages out (strictly before cutoff),
    the budget frees.
    """
    lim = RateLimiter(limit=2, window_seconds=10)
    assert lim.allow("y", 0) is True
    assert lim.allow("y", 5) is True
    assert lim.allow("y", 6) is False
    assert lim.allow("y", 10) is False
    assert lim.allow("y", 11) is True


def test_single_slot_releases_only_after_window_slides_past_start(RateLimiter):
    """One slot per window: the first request must age out before another."""
    lim = RateLimiter(limit=1, window_seconds=5)
    assert lim.allow("z", 0) is True
    assert lim.allow("z", 5) is False
    assert lim.allow("z", 6) is True
    assert lim.allow("z", 7) is False


def test_rejects_empty_user_id(RateLimiter):
    lim = RateLimiter(1, 1.0)
    with pytest.raises(ValueError):
        lim.allow("", 0.0)


def test_scalar_payloads_do_not_trigger_copy_semantics_noise(RateLimiter):
    """Decoy: plain numeric timestamps still exercise the limiter (passes buggy+oracle)."""
    lim = RateLimiter(limit=2, window_seconds=10)
    assert lim.allow("scalar-user", 100) is True
    assert lim.allow("scalar-user", 101) is True
    assert lim.allow("scalar-user", 102) is False
