import pytest

from pytest_mock_resources.companions import companion_value, with_companions
from pytest_mock_resources.fixture.base import asyncio_fixture, generate_fixture_id
from pytest_mock_resources.fixture.postgres.fixture import (
    _async_fixture,
    _credentials_fixture,
    _sync_fixture,
)
from pytest_mock_resources.fixture.redshift.patch import psycopg2, sqlalchemy
from pytest_mock_resources.fixture.redshift.udf import REDSHIFT_UDFS
from pytest_mock_resources.hooks import use_cleanup_databases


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
    fixture_id = generate_fixture_id(enabled=template_database, name="pg")

    ordered_actions = (*ordered_actions, REDSHIFT_UDFS)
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
    def credentials(*_, pytestconfig, pmr_redshift_container):
        yield from _credentials_fixture(
            pmr_redshift_container,
            engine_manager_kwargs,
            engine_kwargs_,
            async_=async_,
            fixture="redshift",
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
            configure_engine=sqlalchemy.register_redshift_behavior,
        )

    @pytest.fixture(scope=scope)
    def _sync(*_, request, pytestconfig, pmr_redshift_container):
        for engine, conn in _sync_fixture(
            pmr_redshift_container,
            engine_manager_kwargs,
            engine_kwargs_,
            fixture="redshift",
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
            credentials=companion_value(request, "credentials", lambda: None),
            configure_engine=sqlalchemy.register_redshift_behavior,
        ):
            with psycopg2.patch_connect(pmr_redshift_container, engine.url.database):
                yield conn

    async def _async(*_, request, pytestconfig, pmr_redshift_container):
        fixture = _async_fixture(
            pmr_redshift_container,
            engine_manager_kwargs,
            engine_kwargs_,
            fixture="redshift",
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
            credentials=companion_value(request, "credentials", lambda: None),
            configure_engine=sqlalchemy.register_redshift_behavior,
        )
        async for _, conn in fixture:
            yield conn

    client = asyncio_fixture(_async, scope=scope) if async_ else _sync
    return with_companions(client, scope=scope, credentials=credentials)
