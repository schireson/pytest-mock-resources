from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.mssql.config import MssqlConfig
from pytest_mock_resources.fixture.mssql.container import (
    mssql_config_fixture,
    pmr_mssql_config,
    pmr_mssql_container,
)

__all__ = [
    "MssqlConfig",
    "mssql_fixture",
    "create_mssql_fixture",
    "mssql_config_fixture",
    "pmr_mssql_config",
    "pmr_mssql_container",
]


def mssql_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    engine_kwargs=None,
    cleanup_databases=None,
):
    """Produce a SQL Server fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server, and each test gets its own newly created database.

    Arguments:
        ordered_actions: Any number of ordered actions to be run on test setup.
        scope: Passthrough pytest's fixture scope.
        tables: Subsets the tables created by `ordered_actions`. This is generally
            most useful when a model-base was specified in `ordered_actions`.
        session: Whether to return a session instead of an engine directly. This can
            either be a bool or a callable capable of producing a session.
        engine_kwargs: Optional set of kwargs to send into the engine on creation.
        cleanup_databases: When True, the per-test database created by this fixture is dropped
            when the fixture's scope ends, even if the test failed. Connections still open to it
            are rolled back first. When left unspecified, this follows the
            `--pmr-cleanup-databases`/`--no-pmr-cleanup-databases` command line flags, then the
            `pmr_cleanup_databases` ini setting, and otherwise defaults to True.
    """
    with require_extra(sqlalchemy="sqlalchemy"):
        from pytest_mock_resources.fixture.mssql.fixture import mssql_fixture as impl

    return impl(
        *ordered_actions,
        scope=scope,
        tables=tables,
        session=session,
        engine_kwargs=engine_kwargs,
        cleanup_databases=cleanup_databases,
    )


# Backwards compatible name.
create_mssql_fixture = mssql_fixture
