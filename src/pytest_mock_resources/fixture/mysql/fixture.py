import pytest
import sqlalchemy
import sqlalchemy.exc
from sqlalchemy import text

from pytest_mock_resources.companions import companion_value, with_companions
from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.sqlalchemy import EngineManager


def mysql_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    engine_kwargs=None,
):
    @pytest.fixture(scope=scope)
    def credentials(*_, pmr_mysql_container):
        return _create_credentials(pmr_mysql_container)

    @pytest.fixture(scope=scope)
    def client(*_, request, pmr_mysql_container):
        credentials = companion_value(
            request, "credentials", lambda: _create_credentials(pmr_mysql_container)
        )
        engine = connect(credentials, **(engine_kwargs or {}))

        engine_manager = EngineManager.create(
            fixture="mysql",
            dynamic_actions=ordered_actions,
            tables=tables,
            session=session,
        )
        for _, conn in engine_manager.manage_sync(engine, credentials=credentials):
            yield conn

    return with_companions(client, scope=scope, credentials=credentials)


def _create_credentials(config):
    return config.credentials(_create_clean_database(config))


def _create_clean_database(config):
    root_engine = connect(config.credentials(config.root_database), isolation_level="AUTOCOMMIT")

    try:
        with root_engine.begin() as conn:
            try:
                conn.execute(
                    text(
                        """
                    CREATE TABLE IF NOT EXISTS pytest_mock_resource_db(
                        id serial
                    );
                    """
                    )
                )
            except (sqlalchemy.exc.IntegrityError, sqlalchemy.exc.ProgrammingError):
                # A race condition may occur during table creation if:
                #  - another process has already created the table
                #  - the current process begins creating the table
                #  - the other process commits the table creation
                #  - the current process tries to commit the table creation
                pass

            conn.execute(text("INSERT INTO pytest_mock_resource_db VALUES (DEFAULT)"))
            result = conn.execute(text("SELECT LAST_INSERT_ID()"))
            id_ = next(iter(result))[0]
            database_name = f"pytest_mock_resource_db_{id_}"

            conn.execute(text(f"CREATE DATABASE {database_name}"))
    finally:
        root_engine.dispose()

    return database_name


def connect(credentials, **engine_kwargs):
    """Create an engine for `credentials`, verifying that it is connected."""
    with require_extra(pymysql="mysql"):
        import pymysql  # noqa: F401 (the driver used by the `mysql+pymysql` url)

    engine = credentials.create_engine(**engine_kwargs)

    # Verify engine is connected
    engine.connect().close()

    return engine
