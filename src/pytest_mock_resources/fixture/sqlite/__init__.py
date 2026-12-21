from pytest_mock_resources.extras import require_extra

__all__ = ["sqlite_fixture", "create_sqlite_fixture"]


def sqlite_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    decimal_warnings=False,
    postgres_like=True,
):
    """Produce a SQLite fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server.

    Arguments:
        ordered_actions: Any number of ordered actions to be run on test setup.
        scope: Passthrough pytest's fixture scope.
        tables: Subsets the tables created by `ordered_actions`. This is generally
            most useful when a model-base was specified in `ordered_actions`.
        session: Whether to return a session instead of an engine directly. This can
            either be a bool or a callable capable of producing a session.
        decimal_warnings: Whether to show sqlalchemy decimal warnings related to precision loss. The
            default `False` suppresses these warnings. (SQLAlchemy 2 does not emit them.)
        postgres_like: Whether to add extra SQLite features which attempt to mimic postgres
            enough to stand in for it for testing.
    """
    with require_extra(sqlalchemy="sqlalchemy"):
        from pytest_mock_resources.fixture.sqlite.fixture import sqlite_fixture as impl

    return impl(
        *ordered_actions,
        scope=scope,
        tables=tables,
        session=session,
        decimal_warnings=decimal_warnings,
        postgres_like=postgres_like,
    )


# Backwards compatible name.
create_sqlite_fixture = sqlite_fixture
