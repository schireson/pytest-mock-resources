import uuid

import pytest
from sqlalchemy import text

from pytest_mock_resources.container.base import get_container
from pytest_mock_resources.container.mssql import get_sqlalchemy_engine, MssqlConfig
from pytest_mock_resources.hooks import use_cleanup_databases
from pytest_mock_resources.sqlalchemy import EngineManager


@pytest.fixture(scope="session")
def pmr_mssql_config():
    """Override this fixture with a :class:`MssqlConfig` instance to specify different defaults.

    Examples:
        >>> @pytest.fixture(scope='session')
        ... def pmr_mssql_config():
        ...     return MssqlConfig(image="mcr.microsoft.com/mssql/server:2019-latest")
    """
    return MssqlConfig()


@pytest.fixture(scope="session")
def pmr_mssql_container(pytestconfig, pmr_mssql_config):
    yield from get_container(pytestconfig, pmr_mssql_config, interval=1, retries=60)


def create_mssql_fixture(
    *ordered_actions, tables=None, session=None, engine_kwargs=None, cleanup_databases=None
):
    """Produce a SQL Server fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server, and each test gets its own newly created database.

    Arguments:
        ordered_actions: Any number of ordered actions to be run on test setup.
        tables: Subsets the tables created by `ordered_actions`. This is generally
            most useful when a model-base was specified in `ordered_actions`.
        session: Whether to return a session instead of an engine directly. This can
            either be a bool or a callable capable of producing a session.
        engine_kwargs: Optional set of kwargs to send into the engine on creation.
    """

    engine_manager_kwargs = {
        "dynamic_actions": ordered_actions,
        "tables": tables,
        "session": session,
    }

    @pytest.fixture
    def _(pytestconfig, pmr_mssql_container, pmr_mssql_config):
        fixture = _sync_fixture(
            pmr_mssql_config,
            engine_manager_kwargs,
            engine_kwargs or {},
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
        )
        for _, conn in fixture:
            yield conn

    return _


def _sync_fixture(pmr_config, engine_manager_kwargs, engine_kwargs, *, cleanup_databases):
    database_name = _create_clean_database(pmr_config)
    engine = get_sqlalchemy_engine(pmr_config, database_name, **engine_kwargs)

    engine_manager = EngineManager.create(fixture="mssql", **engine_manager_kwargs)
    try:
        yield from engine_manager.manage_sync(engine)
    finally:
        if cleanup_databases:
            _drop_database(pmr_config, database_name)


def _drop_database(config, database_name):
    root_engine = get_sqlalchemy_engine(config, config.root_database, isolation_level="AUTOCOMMIT")
    with root_engine.connect() as conn:
        # SQL Server refuses to drop a database with open connections, so roll those back first.
        conn.execute(
            text(f"ALTER DATABASE [{database_name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE")
        )
        conn.execute(text(f"DROP DATABASE [{database_name}]"))
    root_engine.dispose()


def _create_clean_database(config):
    # A random name needs no shared counter, so concurrent workers can't race over one.
    database_name = f"pytest_mock_resource_db_{uuid.uuid4().hex}"

    root_engine = get_sqlalchemy_engine(config, config.root_database, isolation_level="AUTOCOMMIT")
    with root_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE [{database_name}]"))
    root_engine.dispose()

    return database_name
