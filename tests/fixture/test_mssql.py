from unittest import mock

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from pytest_mock_resources import create_mssql_fixture, MssqlConfig


def test_mssql_container_accepts_queries_on_its_root_database(pmr_mssql_container):
    config = pmr_mssql_container
    url = URL.create(
        "mssql+pymssql",
        username=config.username,
        password=config.password,
        host=config.host,
        port=config.port,
        database=config.root_database,
    )
    engine = create_engine(url)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT DB_NAME()")).scalar()

    engine.dispose()
    assert result == config.root_database


def test_mssql_config_in_ci_uses_sql_servers_standard_port():
    with mock.patch.dict("os.environ", {"CI": "true"}, clear=True):
        config = MssqlConfig()

        assert config.port == 1433


mssql = create_mssql_fixture()
mssql_2 = create_mssql_fixture()


def test_two_mssql_fixtures_in_one_test_are_connected_to_different_databases(mssql, mssql_2):
    with mssql.connect() as conn:
        database_name = conn.execute(text("SELECT DB_NAME()")).scalar()
    with mssql_2.connect() as conn:
        database_name_2 = conn.execute(text("SELECT DB_NAME()")).scalar()

    assert database_name != database_name_2
