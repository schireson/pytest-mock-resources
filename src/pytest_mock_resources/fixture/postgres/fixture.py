import logging
from typing import Callable, cast, Optional

import pytest
import sqlalchemy
import sqlalchemy.exc
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from pytest_mock_resources.companions import companion_value, with_companions
from pytest_mock_resources.container import async_retry, DEFAULT_RETRIES, retry
from pytest_mock_resources.creds import Credentials
from pytest_mock_resources.fixture.base import (
    asyncio_fixture,
    generate_fixture_id,
    run_coroutine,
    Scope,
    warn_drop_failed,
)
from pytest_mock_resources.hooks import use_cleanup_databases
from pytest_mock_resources.sqlalchemy import (
    bifurcate_actions,
    EngineManager,
    normalize_actions,
)
from pytest_mock_resources.templates import record_template

log = logging.getLogger(__name__)


class DatabaseExistsError(RuntimeError):
    """Raise when the database being created already exists.

    This exception commonly occurs during multiprocess test execution, as a
    sentinel for gracefully continuing among test workers which attempt to create
    the same database.
    """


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
    fixture_id = generate_fixture_id(enabled=template_database, name="pg")

    engine_kwargs_ = engine_kwargs or {}
    engine_manager_kwargs = {
        "ordered_actions": ordered_actions,
        "tables": tables,
        "createdb_template": createdb_template,
        "session": session,
        "fixture_id": fixture_id,
        "actions_share_transaction": actions_share_transaction,
    }

    @pytest.fixture(scope=scope)
    def credentials(*_, pytestconfig, pmr_postgres_container):
        yield from _credentials_fixture(
            pmr_postgres_container,
            engine_manager_kwargs,
            engine_kwargs_,
            async_=async_,
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
        )

    @pytest.fixture(scope=scope)
    def _sync(*_, request, pytestconfig, pmr_postgres_container):
        fixture = _sync_fixture(
            pmr_postgres_container,
            engine_manager_kwargs,
            engine_kwargs_,
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
            credentials=companion_value(request, "credentials", lambda: None),
        )
        for _, conn in fixture:
            yield conn

    async def _async(*_, request, pytestconfig, pmr_postgres_container):
        fixture = _async_fixture(
            pmr_postgres_container,
            engine_manager_kwargs,
            engine_kwargs_,
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
            credentials=companion_value(request, "credentials", lambda: None),
        )
        async for _, conn in fixture:
            yield conn

    client = asyncio_fixture(_async, scope=scope) if async_ else _sync
    return with_companions(client, scope=scope, credentials=credentials)


def _credentials_fixture(
    pmr_config,
    engine_manager_kwargs,
    engine_kwargs,
    *,
    async_,
    fixture="postgres",
    cleanup_databases,
    configure_engine: Optional[Callable[[Engine], None]] = None,
):
    """Provide the credentials of a new per-test database, for the `credentials` companion fixture.

    This is a synchronous fixture even for `async_`, because it can be requested by name from an
    already running event loop, so the asynchronous provisioning runs in a loop of its own.
    """
    if async_:
        credentials = run_coroutine(
            _provision_async(
                pmr_config,
                engine_manager_kwargs,
                engine_kwargs,
                fixture=fixture,
                cleanup_databases=cleanup_databases,
                configure_engine=configure_engine,
            )
        )
    else:
        credentials = _provision_sync(
            pmr_config,
            engine_manager_kwargs,
            engine_kwargs,
            fixture=fixture,
            cleanup_databases=cleanup_databases,
            configure_engine=configure_engine,
        )

    try:
        yield credentials

    finally:
        if cleanup_databases:
            if async_:
                run_coroutine(_drop_database_async(pmr_config, credentials.database))
            else:
                _drop_database(pmr_config, credentials.database)


def _sync_fixture(
    pmr_config,
    engine_manager_kwargs,
    engine_kwargs,
    *,
    fixture="postgres",
    cleanup_databases,
    credentials: Optional[Credentials] = None,
    configure_engine: Optional[Callable[[Engine], None]] = None,
):
    """Manage an engine for the database of `credentials`, or else for a new database."""
    owned = credentials is None
    if credentials is None:
        credentials = _provision_sync(
            pmr_config,
            engine_manager_kwargs,
            engine_kwargs,
            fixture=fixture,
            cleanup_databases=cleanup_databases,
            configure_engine=configure_engine,
        )

    try:
        engine_manager = create_fixture_manager(**engine_manager_kwargs, fixture=fixture)
        engine = cast(Engine, credentials.create_engine(**engine_kwargs))
        if configure_engine is not None:
            configure_engine(engine)
        yield from engine_manager.manage_sync(engine, credentials=credentials)

    finally:
        if owned and cleanup_databases:
            _drop_database(pmr_config, credentials.database)


async def _async_fixture(
    pmr_config,
    engine_manager_kwargs,
    engine_kwargs,
    *,
    fixture="postgres",
    cleanup_databases,
    credentials: Optional[Credentials] = None,
    configure_engine: Optional[Callable[[Engine], None]] = None,
):
    """Manage an engine for the database of `credentials`, or else for a new database."""
    owned = credentials is None
    if credentials is None:
        credentials = await _provision_async(
            pmr_config,
            engine_manager_kwargs,
            engine_kwargs,
            fixture=fixture,
            cleanup_databases=cleanup_databases,
            configure_engine=configure_engine,
        )

    try:
        engine_manager = create_fixture_manager(**engine_manager_kwargs, fixture=fixture)
        engine = credentials.create_engine(**engine_kwargs)
        if configure_engine is not None:
            configure_engine(engine.sync_engine)
        async for engine, conn in engine_manager.manage_async(engine, credentials=credentials):
            yield engine, conn

    finally:
        if owned and cleanup_databases:
            await _drop_database_async(pmr_config, credentials.database)


def _provision_sync(
    pmr_config,
    engine_manager_kwargs,
    engine_kwargs,
    *,
    fixture,
    cleanup_databases,
    configure_engine: Optional[Callable[[Engine], None]] = None,
) -> Credentials:
    root_engine = cast(Engine, pmr_config.credentials(pmr_config.root_database).create_engine())
    conn = retry(root_engine.connect, retries=DEFAULT_RETRIES)
    conn.close()
    root_engine.dispose()

    root_engine = cast(
        Engine,
        pmr_config.credentials(pmr_config.root_database).create_engine(autocommit=True),
    )
    with root_engine.connect() as root_conn:
        with root_conn.begin() as trans:
            template_database, template_manager = create_template(
                root_conn, **engine_manager_kwargs, fixture=fixture
            )
            trans.commit()
    root_engine.dispose()

    if template_manager:
        assert template_database
        if cleanup_databases:
            record_template(pmr_config, template_database, async_=False)

        template_engine = cast(
            Engine,
            pmr_config.credentials(template_database).create_engine(**engine_kwargs),
        )
        if configure_engine is not None:
            configure_engine(template_engine)
        with template_engine.connect() as conn:
            with conn.begin() as trans:
                template_manager.run_static_actions(conn)
                trans.commit()
        template_engine.dispose()

    # Everything below is normal per-test context. We create a brand new database distinct from
    # what might have been used for the template database.
    root_engine = cast(
        Engine,
        pmr_config.credentials(pmr_config.root_database).create_engine(autocommit=True),
    )
    with root_engine.connect() as root_conn:
        with root_conn.begin() as trans:
            database_name = _produce_clean_database(root_conn, createdb_template=template_database)
            trans.commit()
    root_engine.dispose()

    return pmr_config.credentials(database_name)


async def _provision_async(
    pmr_config,
    engine_manager_kwargs,
    engine_kwargs,
    *,
    fixture,
    cleanup_databases,
    configure_engine: Optional[Callable[[Engine], None]] = None,
) -> Credentials:
    root_engine = pmr_config.credentials(pmr_config.root_database, async_=True).create_engine(
        autocommit=True
    )

    root_conn = await async_retry(root_engine.connect, retries=DEFAULT_RETRIES)
    await root_conn.close()

    async with root_engine.connect() as root_conn:
        async with root_conn.begin() as trans:
            template_database, template_manager = await root_conn.run_sync(
                create_template, **engine_manager_kwargs, fixture=fixture
            )
            await trans.commit()

    if template_manager:
        assert template_database
        if cleanup_databases:
            record_template(pmr_config, template_database, async_=True)

        engine = pmr_config.credentials(template_database, async_=True).create_engine(
            **engine_kwargs
        )
        if configure_engine is not None:
            configure_engine(engine.sync_engine)
        async with engine.begin() as conn:
            await conn.run_sync(template_manager.run_static_actions)
            await conn.commit()
        await engine.dispose()

    # Everything below is normal per-test context. We create a brand new database distinct from
    # what might have been used for the template database.
    async with root_engine.connect() as root_conn:
        async with root_conn.begin() as trans:
            database_name = await root_conn.run_sync(
                _produce_clean_database, createdb_template=template_database
            )
            await trans.commit()

    await root_engine.dispose()

    return pmr_config.credentials(database_name, async_=True)


def create_template(
    root_connection,
    *,
    ordered_actions,
    session,
    tables,
    createdb_template="template1",
    fixture_id=None,
    actions_share_transaction=None,  # Unused, accepted so the fixture's kwargs can be splatted.
    fixture="postgres",
):
    """Create the template database the fixture's databases are created from, if there is one.

    Returns the database to create the fixture's databases from, and a manager of the template
    when the template was created (rather than having already been created by a prior test).
    """
    template_database = createdb_template
    template_manager = None
    if fixture_id:
        normalized_actions = normalize_actions(ordered_actions, fixture=fixture)
        static_actions, dynamic_actions = bifurcate_actions(normalized_actions)

        try:
            template_database = _produce_clean_database(
                root_connection,
                createdb_template=createdb_template,
                database_name=fixture_id,
                ignore_failure=True,
            )
        except DatabaseExistsError:
            # This implies it's been created during a prior test, and the template should already be
            # populated.
            pass
        else:
            template_manager = EngineManager(
                dynamic_actions,
                static_actions=static_actions,
                session=session,
                tables=tables,
            )

        # The template to be used needs to be changed for the downstream database to the template
        # we created earlier.
        template_database = fixture_id

    return template_database, template_manager


def create_fixture_manager(
    *,
    ordered_actions,
    session,
    tables,
    createdb_template="template1",  # Unused, accepted so the fixture's kwargs can be splatted.
    fixture_id=None,
    actions_share_transaction=None,
    fixture="postgres",
):
    """Create the manager of the actions which run for each of the fixture's databases."""
    normalized_actions = normalize_actions(ordered_actions, fixture=fixture)
    static_actions, dynamic_actions = bifurcate_actions(normalized_actions)

    if fixture_id:
        # With template databases, static actions must be zeroed out so they're only executed once.
        # It only happens in this condition, so that when template databases are **not** used, we
        # execute them during the normal `manage_sync` flow per-test.
        static_actions = []

    return EngineManager(
        dynamic_actions,
        static_actions=static_actions,
        session=session,
        tables=tables,
        actions_share_transaction=actions_share_transaction,
    )


def _produce_clean_database(
    root_conn: Connection,
    *,
    trans=None,
    createdb_template="template1",
    database_name=None,
    ignore_failure=False,
):
    if not database_name:
        database_name = _generate_database_name(root_conn)

    try:
        root_conn.execute(text(f'CREATE DATABASE "{database_name}" template={createdb_template}'))
        root_conn.execute(
            text(f'GRANT ALL PRIVILEGES ON DATABASE "{database_name}" TO CURRENT_USER')
        )
    except (sqlalchemy.exc.IntegrityError, sqlalchemy.exc.ProgrammingError):
        if not ignore_failure:
            raise
        raise DatabaseExistsError()

    return database_name


def _drop_database(pmr_config, database_name):
    root_engine = cast(
        Engine,
        pmr_config.credentials(pmr_config.root_database).create_engine(autocommit=True),
    )
    try:
        with root_engine.connect() as root_conn:
            root_conn.execute(_build_terminate_statement(database_name))
            root_conn.execute(_build_drop_statement(database_name))

    except sqlalchemy.exc.SQLAlchemyError as e:
        warn_drop_failed(database_name, e)

    finally:
        root_engine.dispose()


async def _drop_database_async(pmr_config, database_name):
    root_engine = pmr_config.credentials(pmr_config.root_database, async_=True).create_engine(
        autocommit=True
    )
    try:
        async with root_engine.connect() as root_conn:
            await root_conn.execute(_build_terminate_statement(database_name))
            await root_conn.execute(_build_drop_statement(database_name))

    except sqlalchemy.exc.SQLAlchemyError as e:
        warn_drop_failed(database_name, e)

    finally:
        await root_engine.dispose()


def _build_terminate_statement(database_name):
    # NOTE: `DROP DATABASE ... WITH (FORCE)` only exists from Postgres 13, so open connections are
    #       terminated explicitly instead, which also works on Postgres 9.6 and later.
    return text(
        "SELECT pg_terminate_backend(pid) FROM pg_stat_activity"
        " WHERE datname = :name AND pid <> pg_backend_pid()"
    ).bindparams(name=database_name)


def _build_drop_statement(database_name):
    return text(f'DROP DATABASE IF EXISTS "{database_name}"')


def _generate_database_name(conn):
    try:
        conn.execute(text("CREATE TABLE IF NOT EXISTS pytest_mock_resource_db (id serial);"))
    except (sqlalchemy.exc.IntegrityError, sqlalchemy.exc.ProgrammingError):
        # A race condition may occur during table creation if:
        #  - another process has already created the table
        #  - the current process begins creating the table
        #  - the other process commits the table creation
        #  - the current process tries to commit the table creation
        pass

    result = conn.execute(text("INSERT INTO pytest_mock_resource_db VALUES (DEFAULT) RETURNING id"))
    id_ = next(iter(result))[0]
    return f"pytest_mock_resource_db_{id_}"
