import pytest
from sqlalchemy import text

from pytest_mock_resources import postgres_fixture
from tests import skip_if_not_sqlalchemy2

pg = postgres_fixture(async_=True)


@pytest.mark.asyncio
@skip_if_not_sqlalchemy2
async def test_basic_postgres_fixture_async(pg):
    async with pg.connect() as conn:
        await conn.execute(text("select 1"))
