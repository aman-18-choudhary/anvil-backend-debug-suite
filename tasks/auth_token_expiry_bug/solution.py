"""Oracle: strict exclusive expiry boundary (valid only while current_time < expires_at)."""

from __future__ import annotations


class TokenManager:
    __slots__ = ("_ttl", "_expires_at")

    def __init__(self, time_to_live: float) -> None:
        if time_to_live <= 0:
            raise ValueError("time_to_live must be positive")
        self._ttl = float(time_to_live)
        self._expires_at: dict[str, float] = {}

    @property
    def time_to_live(self) -> float:
        return self._ttl

    def generate(self, token_id: str, current_time: float) -> None:
        if not token_id:
            raise ValueError("token_id must be non-empty")
        t = float(current_time)
        self._expires_at[token_id] = t + self._ttl

    def renew(self, token_id: str, current_time: float) -> bool:
        if token_id not in self._expires_at:
            return False
        t = float(current_time)
        exp = self._expires_at[token_id]
        if t < exp:
            self._expires_at[token_id] = t + self._ttl
            return True
        return False

    def count_unexpired(self, current_time: float) -> int:
        t = float(current_time)
        return sum(1 for exp in self._expires_at.values() if t < exp)
