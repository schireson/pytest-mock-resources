from typing import Union

from sqlalchemy import event
from sqlalchemy.sql.base import Executable

from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.redshift.patch.mock_s3_copy import mock_s3_copy_command
from pytest_mock_resources.fixture.redshift.patch.mock_s3_unload import mock_s3_unload_command
from pytest_mock_resources.fixture.redshift.patch.redshift_ddl import (
    is_redshift_ddl,
    rewrite_redshift_ddl,
)


def register_redshift_behavior(engine):
    """Substitute the default execute method with a custom execute for copy and unload command."""
    event.listen(engine, "before_execute", receive_before_execute, retval=True)
    event.listen(engine, "before_cursor_execute", receive_before_cursor_execute, retval=True)


def receive_before_execute(
    conn, clauseelement: Union[Executable, str], multiparams, params, execution_options=None
):
    """Handle the `before_execute` event.

    Specifically, this only needs to handle the parsing of multiple statements into
    individual cursor executions. Only the final statement's return value will be
    returned.
    """
    if isinstance(clauseelement, Executable):
        return clauseelement, multiparams, params

    *statements, final_statement = parse_multiple_statements(clauseelement)

    cursor = conn.connection.cursor()
    for statement in statements:
        if is_redshift_ddl(statement):
            statement = rewrite_redshift_ddl(statement)
        cursor.execute(statement, *multiparams, **params)

    return final_statement, multiparams, params


def receive_before_cursor_execute(_, cursor, statement: str, parameters, context, executemany):
    """Handle the `before_cursor_execute` event.

    This is where we add support for custom features such as redshift COPY/UNLOAD because
    the query has already been rendered (into a string) at this point.

    Notably, COPY/UNLOAD need to perform extra non-sql behavior and potentially execute
    more than a single query and the interface requires that we return a query. Thus,
    we return a no-op query to be executed by sqlalchemy for certain kinds of supported
    extra features.
    """
    if is_redshift_ddl(statement):
        statement = rewrite_redshift_ddl(statement)

    normalized_statement = statement.strip().lower()
    if normalized_statement.startswith("unload"):
        mock_s3_unload_command(statement, cursor)
        return "SELECT 1", {}

    if normalized_statement.startswith("copy"):
        mock_s3_copy_command(statement, cursor)
        context.should_autocommit = True
        return "SELECT 1", {}
    return statement, parameters


def parse_multiple_statements(statement: str):
    """Split the given sql statement into a list of individual sql statements.

    The statement is tokenized, rather than split on `;`, so that semicolons within string
    literals, comments, and dollar-quoted bodies do not split it. The text of each statement is
    left untouched.
    """
    with require_extra(sqlglot="redshift"):
        import sqlglot
        from sqlglot.errors import TokenError
        from sqlglot.tokens import TokenType

    try:
        tokens = sqlglot.tokenize(statement, read="redshift")
    except TokenError:
        # Let the database report what is wrong with the statement.
        return [statement]

    statements = []
    start = 0
    for token in tokens:
        if token.token_type == TokenType.SEMICOLON:
            statements.append(statement[start : token.start])
            start = token.end + 1
    statements.append(statement[start:])

    # Comment-only fragments (i.e. a comment trailing the final `;`) are not statements.
    statements = [s.strip() for s in statements if sqlglot.tokenize(s, read="redshift")]
    return statements or [statement]
