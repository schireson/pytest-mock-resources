import pytest

from pytest_mock_resources.sqlalchemy import EngineManager
from pytest_mock_resources.sqlalchemy.compat import DeclarativeMeta


def test_bad_actions():
    with pytest.raises(ValueError) as e:
        EngineManager.create(dynamic_actions=["random_string"], fixture="postgres")

    declarative_meta = f"{DeclarativeMeta.__module__}.{DeclarativeMeta.__name__}"
    assert (
        "`random_string` invalid: postgres_fixture function accepts "
        f"`{declarative_meta}`, `collections.abc.Callable`, "
        "`sqlalchemy.sql.schema.MetaData`, or `AbstractAction` subclasses as inputs."
        in str(e.value)
    )
