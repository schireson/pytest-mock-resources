from sqlalchemy import text

from pytest_mock_resources import mysql_fixture, Statements

statements = Statements("CREATE VIEW cool_view as select 3", "CREATE VIEW cool_view_2 as select 1")
mysql = mysql_fixture(statements)


def test_statements_mysql(mysql):
    with mysql.connect() as conn:
        execute = conn.execute(
            text(
                """
            SELECT table_name
            FROM INFORMATION_SCHEMA.views
            WHERE table_name in ('cool_view', 'cool_view_2')
            AND table_schema = (select database())
            ORDER BY table_name
            """
            )
        )

    result = [row[0] for row in execute]
    assert ["cool_view", "cool_view_2"] == result
