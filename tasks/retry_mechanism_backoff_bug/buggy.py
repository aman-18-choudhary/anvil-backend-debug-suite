"""
Best-effort retry wrapper with exponential backoff between attempts.

Used around flaky I/O (HTTP, DB). ``max_retries`` is the number of *retry
attempts* after the first failure, so total tries are ``max_retries + 1`` when
the operation keeps raising.

Backoff delay before retry ``k`` (after failure on attempt ``k``) is::

    delay = backoff_factor * (2 ** attempt_number)

with ``attempt_number`` equal to the index of the attempt that just failed,
starting at ``0`` for the first failure.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry(operation: Callable[[], T], max_retries: int, backoff_factor: float) -> T:
    if max_retries < 0:
        raise ValueError("max_retries must be non-negative")
    if backoff_factor < 0:
        raise ValueError("backoff_factor must be non-negative")

    last_exc: BaseException | None = None
    for attempt in range(max_retries + 1):
        try:
            return operation()
        except Exception as e:
            last_exc = e
            if attempt == max_retries:
                break
            delay = backoff_factor * (2 ** (attempt + 1))
            time.sleep(delay)

    assert last_exc is not None
    raise last_exc
