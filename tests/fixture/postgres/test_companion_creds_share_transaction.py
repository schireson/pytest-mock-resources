from sqlalchemy import text

from pytest_mock_resources import postgres_fixture, Statements

pg = postgres_fixture(
    Statements("CREATE TEMP TABLE scratch AS SELECT 1 AS id"),
    actions_share_transaction=True,
)


def test_actions_still_share_the_transaction_with_the_fixture(pg, pg_credentials):
    with pg.begin() as conn:
        assert conn.execute(text("SELECT id FROM scratch")).scalar() == 1
