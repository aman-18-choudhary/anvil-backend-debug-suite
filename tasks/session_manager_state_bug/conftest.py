import os

import pytest


@pytest.fixture(scope="session")
def SessionManager():
    if os.environ.get("ORACLE") == "1":
        from tasks.session_manager_state_bug import solution as m

        return m.SessionManager
    from tasks.session_manager_state_bug import buggy as m

    return m.SessionManager
