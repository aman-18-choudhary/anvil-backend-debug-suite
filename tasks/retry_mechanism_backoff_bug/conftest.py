import os

import pytest


@pytest.fixture(scope="session")
def retry():
    if os.environ.get("ORACLE") == "1":
        from tasks.retry_mechanism_backoff_bug import solution as m

        return m.retry
    from tasks.retry_mechanism_backoff_bug import buggy as m

    return m.retry
