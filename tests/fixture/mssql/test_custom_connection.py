from sqlalchemy import create_engine, text

from pytest_mock_resources import mssql_fixture
from pytest_mock_resources.sqlalchemy import compat as sa_compat

mssql = mssql_fixture()


def test_create_custom_connection_url(mssql, mssql_credentials):
    engine = create_engine(mssql_credentials.as_url())
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_from_url_kwargs(mssql, mssql_credentials):
    url = sa_compat.URL(**mssql_credentials.as_sqlalchemy_url_kwargs())
    engine = create_engine(url)
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()
