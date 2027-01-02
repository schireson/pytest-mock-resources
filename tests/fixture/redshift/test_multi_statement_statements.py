from sqlalchemy import text

from pytest_mock_resources import redshift_fixture, Statements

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
redshift = redshift_fixture(statements)


def test_multi_statement_statements(redshift):
    with redshift.begin() as conn:
        execute = conn.execute(text("SELECT password FROM account"))

    result = sorted([row[0] for row in execute])
    assert ["password1"] == result
