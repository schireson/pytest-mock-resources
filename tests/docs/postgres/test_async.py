import pytest
from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

# Yields a `sqlalchemy.ext.asyncio.AsyncEngine` (using the `asyncpg` driver).
postgres_async = postgres_fixture(async_=True)


@pytest.mark.asyncio
async def test_async_engine(postgres_async):
    async with postgres_async.connect() as conn:
        result = await conn.execute(text("SELECT 1"))

    assert result.scalar() == 1
