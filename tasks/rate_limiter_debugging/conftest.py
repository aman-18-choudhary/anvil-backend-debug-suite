"""
When ORACLE=1, tests exercise the oracle implementation via a session-scoped fixture.
"""

from __future__ import annotations

import os

import pytest


@pytest.fixture(scope="session")
def RateLimiter():
    if os.environ.get("ORACLE") == "1":
        from tasks.rate_limiter_debugging import solution as m

        return m.RateLimiter
    from tasks.rate_limiter_debugging import buggy as m

    return m.RateLimiter
