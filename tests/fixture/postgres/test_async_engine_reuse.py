from sqlalchemy import text

from pytest_mock_resources import postgres_fixture
from tests import skip_if_not_sqlalchemy2

pg = postgres_fixture(async_=True)


@skip_if_not_sqlalchemy2
def test_engine_reuse(pg, event_loop):
    async def execute(async_engine):
        async with async_engine.connect() as conn:
            await conn.execute(text("select 1"))

    event_loop.run_until_complete(execute(pg))
