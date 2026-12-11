import pytest
import sqlalchemy
import sqlalchemy.exc
from sqlalchemy import text

from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.sqlalchemy import compat as sa_compat
from pytest_mock_resources.sqlalchemy import EngineManager


def mysql_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    engine_kwargs=None,
):
    @pytest.fixture(scope=scope)
    def _(pmr_mysql_container, pmr_mysql_config):
        database_name = _create_clean_database(pmr_mysql_config)
        engine = get_sqlalchemy_engine(
            pmr_mysql_config,
            database_name,
            **(engine_kwargs or {}),
        )

        engine_manager = EngineManager.create(
            fixture="mysql",
            dynamic_actions=ordered_actions,
            tables=tables,
            session=session,
        )
        for _, conn in engine_manager.manage_sync(engine):
            yield conn

    return _


def _create_clean_database(config):
    root_engine = get_sqlalchemy_engine(config, config.root_database, isolation_level="AUTOCOMMIT")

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

    return database_name


def get_sqlalchemy_engine(config, database_name, **engine_kwargs):
    with require_extra(pymysql="mysql"):
        import pymysql  # noqa: F401 (the driver used by the `mysql+pymysql` url)

    url = sa_compat.URL(
        "mysql+pymysql",
        username=config.username,
        password=config.password,
        host=config.host,
        port=config.port,
        database=database_name,
    )

    engine = sqlalchemy.create_engine(url, **engine_kwargs)

    # Verify engine is connected
    engine.connect()

    return engine
