import os

import pytest


@pytest.fixture(scope="session")
def parse_log_lines():
    if os.environ.get("ORACLE") == "1":
        from tasks.log_parsing_inconsistency_bug import solution as m

        return m.parse_log_lines
    from tasks.log_parsing_inconsistency_bug import buggy as m

    return m.parse_log_lines
