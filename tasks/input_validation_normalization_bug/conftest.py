import os

import pytest


@pytest.fixture(scope="session")
def validate_and_normalize():
    if os.environ.get("ORACLE") == "1":
        from tasks.input_validation_normalization_bug import solution as m

        return m.validate_and_normalize
    from tasks.input_validation_normalization_bug import buggy as m

    return m.validate_and_normalize
