"""Behavior tests for ``retry`` with mocked wall-clock sleeps."""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest


def _sleep_target() -> str:
    if os.environ.get("ORACLE") == "1":
        return "tasks.retry_mechanism_backoff_bug.solution.time.sleep"
    return "tasks.retry_mechanism_backoff_bug.buggy.time.sleep"


def test_successful_operation_first_try_no_sleep(retry):
    calls = {"n": 0}

    def op():
        calls["n"] += 1
        return "ok"

    with patch(_sleep_target()) as sl:
        assert retry(op, max_retries=5, backoff_factor=1.0) == "ok"
        sl.assert_not_called()
    assert calls["n"] == 1


def test_retry_once_then_success(retry):
    n = {"v": 0}

    def op():
        n["v"] += 1
        if n["v"] < 2:
            raise RuntimeError("transient")
        return "done"

    with patch(_sleep_target()):
        assert retry(op, max_retries=3, backoff_factor=0.01) == "done"
    assert n["v"] == 2


def test_all_attempts_fail_raises_last_error(retry):
    def op():
        raise ValueError("always")

    with patch(_sleep_target()):
        with pytest.raises(ValueError, match="always"):
            retry(op, max_retries=2, backoff_factor=0.01)


def test_backoff_delays_follow_exponential_spec(retry):
    """After failures on attempts 0 and 1, sleeps use factors 2^0 and 2^1 (with backoff_factor=1)."""
    n = {"v": 0}
    sleeps: list[float] = []

    def op():
        n["v"] += 1
        if n["v"] < 3:
            raise OSError("fail")
        return "ok"

    with patch(_sleep_target(), side_effect=lambda d: sleeps.append(float(d))):
        assert retry(op, max_retries=4, backoff_factor=1.0) == "ok"

    assert sleeps == [1.0, 2.0]


def test_max_retries_zero_single_attempt_on_failure(retry):
    def op():
        raise RuntimeError("nope")

    with patch(_sleep_target()) as sl:
        with pytest.raises(RuntimeError, match="nope"):
            retry(op, max_retries=0, backoff_factor=1.0)
        sl.assert_not_called()


def test_max_retries_zero_succeeds_without_sleep(retry):
    with patch(_sleep_target()) as sl:
        assert retry(lambda: 42, max_retries=0, backoff_factor=1.0) == 42
        sl.assert_not_called()


def test_operation_succeeds_on_final_allowed_attempt(retry):
    n = {"v": 0}

    def op():
        n["v"] += 1
        if n["v"] < 4:
            raise ConnectionError("x")
        return "late"

    with patch(_sleep_target()):
        assert retry(op, max_retries=3, backoff_factor=0.01) == "late"
    assert n["v"] == 4


def test_first_retry_delay_matches_2_pow_0(retry):
    n = {"v": 0}
    delays: list[float] = []

    def op():
        n["v"] += 1
        if n["v"] < 2:
            raise RuntimeError("retry me")
        return 1

    with patch(_sleep_target(), side_effect=lambda d: delays.append(float(d))):
        assert retry(op, max_retries=2, backoff_factor=3.0) == 1

    assert delays == [3.0]
