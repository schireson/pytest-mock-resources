from sqlalchemy import create_engine, text

from pytest_mock_resources.sqlalchemy.compat import URL


def test_mssql_container_accepts_queries_on_its_root_database(pmr_mssql_container):
    config = pmr_mssql_container
    url = URL(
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
