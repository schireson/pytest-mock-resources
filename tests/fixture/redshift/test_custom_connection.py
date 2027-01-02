from sqlalchemy import create_engine, text

from pytest_mock_resources import redshift_fixture
from pytest_mock_resources.sqlalchemy import compat as sa_compat

redshift = redshift_fixture()


def test_create_custom_connection_url(redshift, redshift_credentials):
    engine = create_engine(redshift_credentials.as_url())
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()


def test_create_custom_connection_from_url_kwargs(redshift, redshift_credentials):
    url = sa_compat.URL(**redshift_credentials.as_sqlalchemy_url_kwargs())
    engine = create_engine(url)
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    engine.dispose()
