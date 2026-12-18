from sqlalchemy import text

from pytest_mock_resources import mssql_fixture, Statements

mssql = mssql_fixture(
    # SQL Server requires every column of a view to be named.
    Statements(
        "CREATE VIEW cool_view AS SELECT 3 AS value",
        "CREATE VIEW cool_view_2 AS SELECT 1 AS value",
    )
)


def test_statements_mssql(mssql):
    with mssql.connect() as conn:
        execute = conn.execute(
            text(
                """
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.VIEWS
            WHERE TABLE_NAME in ('cool_view', 'cool_view_2')
            ORDER BY TABLE_NAME
            """
            )
        )
        result = [row[0] for row in execute]

    assert ["cool_view", "cool_view_2"] == result
