from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.base import Scope
from pytest_mock_resources.fixture.postgres.config import PostgresConfig
from pytest_mock_resources.fixture.postgres.container import (
    create_postgres_config_fixture,
    create_postgres_container_fixture,
    pmr_postgres_config,
    pmr_postgres_container,
    postgres_config_fixture,
    postgres_container_fixture,
)

__all__ = [
    "PostgresConfig",
    "postgres_config_fixture",
    "create_postgres_config_fixture",
    "postgres_container_fixture",
    "create_postgres_container_fixture",
    "postgres_fixture",
    "create_postgres_fixture",
    "pmr_postgres_config",
    "pmr_postgres_container",
]


def postgres_fixture(
    *ordered_actions,
    scope: Scope = "function",
    tables=None,
    session=None,
    async_=False,
    createdb_template="template1",
    engine_kwargs=None,
    template_database=True,
    actions_share_transaction=None,
    cleanup_databases=None,
):
    """Produce a Postgres fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server.

    Arguments:
        ordered_actions: Any number of ordered actions to be run on test setup.
        scope: Passthrough pytest's fixture scope.
        tables: Subsets the tables created by `ordered_actions`. This is generally
            most useful when a model-base was specified in `ordered_actions`.
        session: Whether to return a session instead of an engine directly. This can
            either be a bool or a callable capable of producing a session.
        async_: Whether to return an async fixture/client.
        createdb_template: The template database used to create sub-databases. "template1" is the
            default chosen when no template is specified.
        engine_kwargs: Optional set of kwargs to send into the engine on creation.
        template_database: Defaults to True. When True, amortizes the cost of performing database
            setup through `ordered_actions`, by performing them once into a postgres "template"
            database, then creating all subsequent per-test databases from that template.
        actions_share_transaction: When True, the transaction used by `ordered_actions` context
            will be the same as the one handed to the test function. This is required in order
            to support certain usages of `ordered_actions, such as the creation of temp tables
            through a `Statements` object. By default, this behavior is enabled for synchronous
            fixtures for backwards compatibility; and disabled by default for
            asynchronous fixtures (the way v2-style/async features work in SQLAlchemy can lead
            to bad default behavior).
        cleanup_databases: When True, the per-test database created by this fixture is dropped
            when the fixture's scope ends, even if the test failed. The template database this
            fixture created is dropped when the container fixture ends, after every fixture using
            the container has finished. Only databases PMR created are dropped, and this is
            independent of `pmr_cleanup_container`. Connections still open to a database are
            terminated first. A failure to drop emits a :class:`DatabaseDropWarning` naming the
            database. A database which is already gone is ignored. When left unspecified, this
            follows the `--pmr-cleanup-databases`/`--no-pmr-cleanup-databases` command line
            flags, then the `pmr_cleanup_databases` ini setting, and otherwise defaults to True.
    """
    with require_extra(sqlalchemy="sqlalchemy"):
        from pytest_mock_resources.fixture.postgres.fixture import postgres_fixture as impl

    return impl(
        *ordered_actions,
        scope=scope,
        tables=tables,
        session=session,
        async_=async_,
        createdb_template=createdb_template,
        engine_kwargs=engine_kwargs,
        template_database=template_database,
        actions_share_transaction=actions_share_transaction,
        cleanup_databases=cleanup_databases,
    )


# Backwards compatible name.
create_postgres_fixture = postgres_fixture
