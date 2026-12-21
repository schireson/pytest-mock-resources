import pytest

from pytest_mock_resources import postgres_fixture

pg = postgres_fixture(async_=True)
pg_session = postgres_fixture(async_=True, session=True)


@pytest.mark.asyncio
async def test_postgres_async_pmr_credentials(pg):
    assert pg.sync_engine.pmr_credentials


@pytest.mark.asyncio
async def test_postgres_async_session_pmr_credentials(pg_session):
    assert (await pg_session.connection()).sync_engine.pmr_credentials
