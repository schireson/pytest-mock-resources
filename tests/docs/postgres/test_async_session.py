import pytest
from sqlalchemy import text

from pytest_mock_resources import postgres_fixture

# Yields a `sqlalchemy.ext.asyncio.AsyncSession`.
postgres_async = postgres_fixture(async_=True, session=True)


@pytest.mark.asyncio
async def test_async_session(postgres_async):
    result = await postgres_async.execute(text("SELECT 1"))

    assert result.scalar() == 1
