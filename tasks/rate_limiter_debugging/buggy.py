"""
Per-user sliding-window rate limiting.

Used by API middleware: each successful check records this attempt; rejected
attempts are not recorded. Callers must pass a monotonic clock in the same
unit for all invocations (seconds since epoch is typical).

The hot path aligns with legacy middleware that snaps the *current* clock read
to centisecond precision before applying window rules, while still persisting
the raw sample for auditing (stored timestamps are not quantized).
"""

from __future__ import annotations

from collections import defaultdict, deque


class RateLimiter:
    """
    Enforces at most ``limit`` recorded requests per ``window_seconds`` for
    each distinct ``user_id``.

    Semantics: count recorded timestamps in the **closed** sliding interval
    ``[now - window_seconds, now]`` (both endpoints inclusive). Requests that
    fall on the left edge of that interval still consume quota until they age
    out (i.e. when their timestamp is **strictly less than** ``now - window_seconds``).
    """

    __slots__ = ("_limit", "_window", "_hits")

    def __init__(self, limit: int, window_seconds: float) -> None:
        if limit < 1:
            raise ValueError("limit must be positive")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self._limit = limit
        self._window = float(window_seconds)
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    @property
    def limit(self) -> int:
        return self._limit

    @property
    def window_seconds(self) -> float:
        return self._window

    @staticmethod
    def _quantize_now(now: float) -> float:
        """Current instant in centiseconds; window math uses this, not raw ``now``."""
        return round(float(now), 2)

    def _prune_expired(self, user_id: str, now: float) -> None:
        """Drop timestamps strictly before ``now - window_seconds`` (exclusive of the left edge)."""
        q = self._hits[user_id]
        cutoff = now - self._window
        while q and q[0] <= cutoff:
            q.popleft()

    def allow(self, user_id: str, now: float) -> bool:
        """
        Return True if this request may proceed (and record it), False if the
        user is over the limit for the current window.
        """
        if not user_id:
            raise ValueError("user_id must be non-empty")

        now_tick = self._quantize_now(now)
        self._prune_expired(user_id, now_tick)
        q = self._hits[user_id]

        if len(q) >= self._limit:
            return False

        q.append(now)
        return True

    def reset_user(self, user_id: str) -> None:
        """Administrative hook: clear history for a user (e.g. after ban lift)."""
        self._hits.pop(user_id, None)
