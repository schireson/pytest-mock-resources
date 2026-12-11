from contextlib import contextmanager
from typing import Optional

import pytest
import sqlalchemy
import sqlalchemy.exc
from sqlalchemy import text

from pytest_mock_resources.companions import companion_value, with_companions
from pytest_mock_resources.creds import Credentials
from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.base import warn_drop_failed
from pytest_mock_resources.hooks import use_cleanup_databases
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
    def credentials(*_, pytestconfig, pmr_mssql_container):
        with _provisioned(
            pmr_mssql_container,
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
        ) as credentials:
            yield credentials

    @pytest.fixture(scope=scope)
    def client(*_, request, pytestconfig, pmr_mssql_container):
        fixture = _sync_fixture(
            pmr_mssql_container,
            engine_manager_kwargs,
            engine_kwargs or {},
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
            credentials=companion_value(request, "credentials", lambda: None),
        )
        for _, conn in fixture:
            yield conn

    return with_companions(client, scope=scope, credentials=credentials)


@contextmanager
def _provisioned(config, *, cleanup_databases):
    """Provide the credentials of a new database, which is dropped afterwards if requested."""
    database_name = _create_clean_database(config)
    try:
        yield config.credentials(database_name)
    finally:
        if cleanup_databases:
            _drop_database(config, database_name)


def _sync_fixture(
    pmr_config,
    engine_manager_kwargs,
    engine_kwargs,
    *,
    cleanup_databases,
    credentials: Optional[Credentials] = None,
):
    """Manage an engine for the database of `credentials`, or else for a new database."""
    engine_manager = EngineManager.create(fixture="mssql", **engine_manager_kwargs)

    if credentials is not None:
        engine = connect(credentials, **engine_kwargs)
        yield from engine_manager.manage_sync(engine, credentials=credentials)
        return

    with _provisioned(pmr_config, cleanup_databases=cleanup_databases) as credentials:
        engine = connect(credentials, **engine_kwargs)
        yield from engine_manager.manage_sync(engine, credentials=credentials)


def _drop_database(config, database_name):
    try:
        root_engine = connect(
            config.credentials(config.root_database), isolation_level="AUTOCOMMIT"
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
    root_engine = connect(config.credentials(config.root_database), isolation_level="AUTOCOMMIT")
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


def connect(credentials, **engine_kwargs):
    """Create an engine for `credentials`, verifying that it is connected."""
    with require_extra(pymssql="mssql"):
        import pymssql  # noqa: F401 (the driver used by the `mssql+pymssql` url)

    engine = credentials.create_engine(**engine_kwargs)

    # Verify engine is connected
    engine.connect().close()

    return engine
