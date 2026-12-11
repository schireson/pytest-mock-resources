import pytest
import sqlalchemy
import sqlalchemy.exc
from sqlalchemy import text

from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.base import warn_drop_failed
from pytest_mock_resources.hooks import use_cleanup_databases
from pytest_mock_resources.sqlalchemy import compat as sa_compat
from pytest_mock_resources.sqlalchemy import EngineManager


def mssql_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    engine_kwargs=None,
    cleanup_databases=None,
):
    engine_manager_kwargs = {
        "dynamic_actions": ordered_actions,
        "tables": tables,
        "session": session,
    }

    @pytest.fixture(scope=scope)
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
    engine_manager = EngineManager.create(fixture="mssql", **engine_manager_kwargs)

    database_name = _create_clean_database(pmr_config)
    try:
        engine = get_sqlalchemy_engine(pmr_config, database_name, **engine_kwargs)
        yield from engine_manager.manage_sync(engine)
    finally:
        if cleanup_databases:
            _drop_database(pmr_config, database_name)


def _drop_database(config, database_name):
    try:
        root_engine = get_sqlalchemy_engine(
            config, config.root_database, isolation_level="AUTOCOMMIT"
        )
        try:
            with root_engine.connect() as conn:
                # SQL Server refuses to drop a database with open connections, so roll those back
                # first.
                conn.execute(
                    text(
                        f"IF DB_ID(N'{database_name}') IS NOT NULL"
                        " BEGIN"
                        f" ALTER DATABASE [{database_name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE;"
                        f" DROP DATABASE [{database_name}];"
                        " END"
                    )
                )
        finally:
            root_engine.dispose()
    except sqlalchemy.exc.SQLAlchemyError as e:
        warn_drop_failed(database_name, e)


_TABLE_ALREADY_EXISTS = 2714


def _create_clean_database(config):
    root_engine = get_sqlalchemy_engine(config, config.root_database, isolation_level="AUTOCOMMIT")
    try:
        with root_engine.connect() as conn:
            try:
                conn.execute(
                    text(
                        "IF OBJECT_ID(N'pytest_mock_resource_db') IS NULL"
                        " CREATE TABLE pytest_mock_resource_db (id INT IDENTITY PRIMARY KEY)"
                    )
                )
            except sqlalchemy.exc.OperationalError as e:
                # Another process can create the table between the check and the CREATE TABLE.
                if e.orig.args[0] != _TABLE_ALREADY_EXISTS:
                    raise

            result = conn.execute(
                text("INSERT INTO pytest_mock_resource_db OUTPUT inserted.id DEFAULT VALUES")
            )
            database_name = f"pytest_mock_resource_db_{result.scalar()}"

            conn.execute(text(f"CREATE DATABASE [{database_name}]"))
    finally:
        root_engine.dispose()

    return database_name


def get_sqlalchemy_engine(config, database_name, **engine_kwargs):
    with require_extra(pymssql="mssql"):
        import pymssql  # noqa: F401 (the driver used by the `mssql+pymssql` url)

    url = sa_compat.URL(
        "mssql+pymssql",
        username=config.username,
        password=config.password,
        host=config.host,
        port=config.port,
        database=database_name,
    )
    engine = sqlalchemy.create_engine(url, **engine_kwargs)

    # Verify engine is connected
    engine.connect().close()

    return engine
