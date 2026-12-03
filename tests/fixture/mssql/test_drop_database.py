from sqlalchemy import text

from pytest_mock_resources.container.mssql import get_sqlalchemy_engine
from pytest_mock_resources.fixture.mssql import _sync_fixture

MANAGER_KWARGS = {
    "dynamic_actions": (),
    "tables": None,
    "session": None,
}


def test_database_is_dropped_when_enabled(pmr_mssql_container, pmr_mssql_config):
    fixture = _sync_fixture(pmr_mssql_config, MANAGER_KWARGS, {}, cleanup_databases=True)
    engine, _ = next(fixture)
    database_name = engine.url.database
    assert database_name in list_databases(pmr_mssql_config)

    fixture.close()

    assert database_name not in list_databases(pmr_mssql_config)


def list_databases(config):
    engine = get_sqlalchemy_engine(config, config.root_database)
    with engine.connect() as conn:
        names = conn.execute(text("SELECT name FROM sys.databases")).scalars().all()
    engine.dispose()
    return names
