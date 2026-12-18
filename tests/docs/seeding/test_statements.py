from sqlalchemy import text

from pytest_mock_resources import sqlite_fixture, Statements

statements = Statements(
    """
    CREATE TABLE account (
        user_id INTEGER PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL
    )
    """,
    "INSERT INTO account VALUES (1, 'user1')",
    # SQLAlchemy constructs are accepted as well as strings.
    text("INSERT INTO account VALUES (2, 'user2')"),
)

db = sqlite_fixture(statements)


def test_statements_are_executed(db):
    with db.connect() as conn:
        usernames = conn.execute(text("SELECT username FROM account ORDER BY user_id")).scalars()

        assert list(usernames) == ["user1", "user2"]
