import os

import pytest

from pytest_mock_resources.sqlalchemy import compat as sqlalchemy

is_at_least_sqlalchemy2 = sqlalchemy.version.startswith("2.")

skip_if_ci = pytest.mark.skipif(
    os.environ.get("CI") == "true",
    reason="Incompatible with CI behavior",
)
