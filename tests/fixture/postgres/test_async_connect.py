import pytest
from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

pg = postgres_fixture(async_=True)


@pytest.mark.asyncio
async def test_basic_postgres_fixture_async(pg):
    async with pg.connect() as conn:
        await conn.execute(text("select 1"))
