from sqlalchemy import text

from pytest_mock_resources import postgres_fixture, Statements

statements = Statements("CREATE VIEW cool_view as select 3", "CREATE VIEW cool_view_2 as select 1")
pg = postgres_fixture(statements)


def test_statements_postgres(pg):
    with pg.connect() as conn:
        execute = conn.execute(
            text(
                """
            SELECT table_name
            FROM INFORMATION_SCHEMA.views
            WHERE table_name in ('cool_view', 'cool_view_2')
            ORDER BY table_name
            """
            )
        )

    result = [row[0] for row in execute]
    assert ["cool_view", "cool_view_2"] == result
