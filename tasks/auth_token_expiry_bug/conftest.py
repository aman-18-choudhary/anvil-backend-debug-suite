import os

import pytest


@pytest.fixture(scope="session")
def TokenManager():
    if os.environ.get("ORACLE") == "1":
        from tasks.auth_token_expiry_bug import solution as m

        return m.TokenManager
    from tasks.auth_token_expiry_bug import buggy as m

    return m.TokenManager
