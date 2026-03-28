import os

import pytest


@pytest.fixture(scope="session")
def paginate():
    if os.environ.get("ORACLE") == "1":
        from tasks.pagination_cursor_bug import solution as m

        return m.paginate
    from tasks.pagination_cursor_bug import buggy as m

    return m.paginate
