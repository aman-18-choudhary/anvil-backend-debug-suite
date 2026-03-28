"""Behavior tests for SessionManager."""

from __future__ import annotations

import pytest


def test_create_session_rejects_empty_user_id(SessionManager):
    with pytest.raises(ValueError, match="non-empty"):
        SessionManager().create_session("")


def test_create_and_fetch_active_session(SessionManager):
    sm = SessionManager()
    sid = sm.create_session("user-1")
    got = sm.get_session(sid)
    assert got is not None
    assert got["session_id"] == sid
    assert got["user_id"] == "user-1"
    assert got["active"] is True


def test_invalidate_then_get_returns_none(SessionManager):
    sm = SessionManager()
    sid = sm.create_session("u")
    sm.invalidate_session(sid)
    assert sm.get_session(sid) is None


def test_fetch_returns_none_for_unknown_id(SessionManager):
    sm = SessionManager()
    sm.create_session("a")
    assert sm.get_session("not-a-real-session-id") is None


def test_multiple_sessions_independent(SessionManager):
    sm = SessionManager()
    s1 = sm.create_session("alice")
    s2 = sm.create_session("bob")
    sm.invalidate_session(s1)
    assert sm.get_session(s1) is None
    g2 = sm.get_session(s2)
    assert g2 is not None and g2["user_id"] == "bob" and g2["active"] is True


def test_repeated_invalidate_is_idempotent(SessionManager):
    sm = SessionManager()
    sid = sm.create_session("x")
    sm.invalidate_session(sid)
    sm.invalidate_session(sid)
    assert sm.get_session(sid) is None


def test_get_snapshot_does_not_mutate_internal_state(SessionManager):
    sm = SessionManager()
    sid = sm.create_session("y")
    snap = sm.get_session(sid)
    assert snap is not None
    snap["active"] = False
    again = sm.get_session(sid)
    assert again is not None and again["active"] is True
