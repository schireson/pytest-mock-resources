"""Every example included by the documentation lives here, so the docs cannot drift from the code.

Each file is self-contained (the "application code" it tests is defined in the same file), because
the docs show whole files, and a reader should be able to copy one and run it.
"""
from importlib.util import find_spec
from pathlib import Path

import pytest

from tests import is_at_least_sqlalchemy2

_HERE = Path(__file__).parent

# The examples are written against SQLAlchemy 2.0, which the oldest versions we test against lack.
collect_ignore_glob = [] if is_at_least_sqlalchemy2 else ["*/test_*.py"]

# Some examples import the client library of their resource directly, which a base install (one
# without the extras) does not have.
_CLIENTS = {
    "credentials": "psycopg2",
    "mongo": "pymongo",
    "redis": "redis",
    "moto": "boto3",
    "redshift": "boto3",
}
collect_ignore_glob += [
    f"{directory}/test_*.py" for directory, module in _CLIENTS.items() if find_spec(module) is None
]

# The directory of an example determines the (docker-based) resource it needs, so that the
# examples themselves do not need to carry markers.
_RESOURCE_MARKERS = {
    "quickstart": "postgres",
    "credentials": "postgres",
    "isolation": "postgres",
    "postgres": "postgres",
    "redshift": "redshift",
    "mysql": "mysql",
    "mssql": "mssql",
    "mongo": "mongo",
    "redis": "redis",
    "moto": "moto",
}


def pytest_collection_modifyitems(items):
    for item in items:
        try:
            resource_dir = item.path.relative_to(_HERE).parts[0]
        except ValueError:
            continue

        marker = _RESOURCE_MARKERS.get(resource_dir)
        if marker:
            item.add_marker(getattr(pytest.mark, marker))
