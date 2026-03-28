import os

import pytest


@pytest.fixture(scope="session")
def LRUCache():
    if os.environ.get("ORACLE") == "1":
        from tasks.lru_cache_eviction_bug import solution as m

        return m.LRUCache
    from tasks.lru_cache_eviction_bug import buggy as m

    return m.LRUCache
