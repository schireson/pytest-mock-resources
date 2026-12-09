from sqlalchemy import text

from pytest_mock_resources import (
    create_mssql_fixture,
    create_mysql_fixture,
    create_postgres_fixture,
    create_redshift_fixture,
    create_sqlite_fixture,
    Statements,
)

statements = Statements("CREATE VIEW cool_view as select 3", "CREATE VIEW cool_view_2 as select 1")
postgres = create_postgres_fixture(statements)
sqlite = create_sqlite_fixture(statements)
mysql = create_mysql_fixture(statements)
mssql = create_mssql_fixture(
    # SQL Server requires every column of a view to be named.
    Statements(
        "CREATE VIEW cool_view AS SELECT 3 AS value",
        "CREATE VIEW cool_view_2 AS SELECT 1 AS value",
    )
)


def test_statements_postgres(postgres):
    with postgres.connect() as conn:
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


statements = Statements(
    text(
        """
    CREATE TABLE account(
     user_id serial PRIMARY KEY,
     username VARCHAR (50) UNIQUE NOT NULL,
     password VARCHAR (50) NOT NULL
    );
    INSERT INTO account VALUES (1, 'user1', 'password1')
    """
    )
)
redshift = create_redshift_fixture(statements)


def test_multi_statement_statements(redshift):
    with redshift.begin() as conn:
        execute = conn.execute(text("SELECT password FROM account"))

    result = sorted([row[0] for row in execute])
    assert ["password1"] == result
