import os

import pytest


@pytest.fixture(scope="session")
def ApiResponseCache():
    if os.environ.get("ORACLE") == "1":
        from tasks.api_response_caching_bug import solution as m

        return m.ApiResponseCache
    from tasks.api_response_caching_bug import buggy as m

    return m.ApiResponseCache
