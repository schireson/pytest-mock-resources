import pytest
from sqlalchemy import text

from pytest_mock_resources import postgres_fixture
from pytest_mock_resources.creds import Credentials
from tests import skip_if_not_sqlalchemy2

pg = postgres_fixture(async_=True)


@pytest.mark.asyncio
@skip_if_not_sqlalchemy2
async def test_async_postgres_credentials_describe_the_database_of_the_fixture(pg, pg_credentials):
    async with pg.connect() as conn:
        database = (await conn.execute(text("SELECT current_database()"))).scalar()

    assert pg_credentials.database == database
    assert pg_credentials == Credentials.from_connection(pg)
