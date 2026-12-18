from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.redshift.config import RedshiftConfig
from pytest_mock_resources.fixture.redshift.container import (
    pmr_redshift_config,
    pmr_redshift_container,
    redshift_config_fixture,
)

__all__ = [
    "RedshiftConfig",
    "redshift_fixture",
    "create_redshift_fixture",
    "redshift_config_fixture",
    "pmr_redshift_config",
    "pmr_redshift_container",
]


def redshift_fixture(
    *ordered_actions,
    scope="function",
    tables=None,
    session=None,
    async_=False,
    createdb_template="template1",
    engine_kwargs=None,
    template_database=True,
    actions_share_transaction=None,
    cleanup_databases=None,
):
    """Produce a Redshift fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server.

    Note that, by default, redshift uses a postgres container as the database server
    and attempts to reintroduce approximations of Redshift features, such as
    S3 COPY/UNLOAD, redshift-specific functions, and other specific behaviors.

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
            when the fixture's scope ends, even if the test failed. When left unspecified, this
            follows the command line flags and ini setting described in
            :func:`postgres_fixture`, and otherwise defaults to True.
    """
    with require_extra(sqlalchemy="sqlalchemy"):
        from pytest_mock_resources.fixture.redshift.fixture import redshift_fixture as impl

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
create_redshift_fixture = redshift_fixture
