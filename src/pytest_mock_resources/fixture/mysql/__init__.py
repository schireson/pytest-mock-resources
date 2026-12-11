from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.mysql.config import MysqlConfig
from pytest_mock_resources.fixture.mysql.container import (
    mysql_config_fixture,
    pmr_mysql_config,
    pmr_mysql_container,
)

__all__ = [
    "MysqlConfig",
    "mysql_fixture",
    "create_mysql_fixture",
    "mysql_config_fixture",
    "pmr_mysql_config",
    "pmr_mysql_container",
]


def mysql_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    engine_kwargs=None,
):
    """Produce a MySQL fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server.

    Arguments:
        ordered_actions: Any number of ordered actions to be run on test setup.
        scope: Passthrough pytest's fixture scope.
        tables: Subsets the tables created by `ordered_actions`. This is generally
            most useful when a model-base was specified in `ordered_actions`.
        session: Whether to return a session instead of an engine directly. This can
            either be a bool or a callable capable of producing a session.
        engine_kwargs: Optional set of kwargs to send into the engine on creation.
    """
    with require_extra(sqlalchemy="sqlalchemy"):
        from pytest_mock_resources.fixture.mysql.fixture import mysql_fixture as impl

    return impl(
        *ordered_actions,
        scope=scope,
        tables=tables,
        session=session,
        engine_kwargs=engine_kwargs,
    )


# Backwards compatible name.
create_mysql_fixture = mysql_fixture
