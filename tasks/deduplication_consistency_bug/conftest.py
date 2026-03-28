import os

import pytest


@pytest.fixture(scope="session")
def remove_duplicates():
    if os.environ.get("ORACLE") == "1":
        from tasks.deduplication_consistency_bug import solution as m

        return m.remove_duplicates
    from tasks.deduplication_consistency_bug import buggy as m

    return m.remove_duplicates
