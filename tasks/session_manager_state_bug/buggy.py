"""
In-memory session registry for authenticated web requests.

Sessions are keyed by opaque ``session_id`` strings. ``get_session`` only
returns data for records that are still marked active; ``invalidate_session``
marks a session inactive so subsequent lookups fail closed.
"""

from __future__ import annotations

import uuid
from typing import Any


class SessionManager:
    __slots__ = ("_by_id",)

    def __init__(self) -> None:
        self._by_id: dict[str, dict[str, Any]] = {}

    def create_session(self, user_id: str) -> str:
        if not user_id:
            raise ValueError("user_id must be non-empty")
        session_id = str(uuid.uuid4())
        self._by_id[session_id] = {
            "session_id": session_id,
            "user_id": user_id,
            "active": True,
        }
        return session_id

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        row = self._by_id.get(session_id)
        if row is None or not row.get("active"):
            return None
        return dict(row)

    def invalidate_session(self, session_id: str) -> None:
        row = self._by_id.get(session_id)
        if row is None:
            return
        row = {**row, "active": False}
