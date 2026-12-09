import pytest

from pytest_mock_resources.fixture.base import asyncio_fixture, generate_fixture_id
from pytest_mock_resources.fixture.postgres.fixture import _async_fixture, _sync_fixture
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
    def _sync(*_, pytestconfig, pmr_redshift_container, pmr_redshift_config):
        for engine, conn in _sync_fixture(
            pmr_redshift_config,
            engine_manager_kwargs,
            engine_kwargs_,
            fixture="redshift",
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
        ):
            sqlalchemy.register_redshift_behavior(engine)
            with psycopg2.patch_connect(pmr_redshift_config, engine.url.database):
                yield conn

    async def _async(*_, pytestconfig, pmr_redshift_container, pmr_redshift_config):
        fixture = _async_fixture(
            pmr_redshift_config,
            engine_manager_kwargs,
            engine_kwargs_,
            fixture="redshift",
            cleanup_databases=use_cleanup_databases(pytestconfig, override=cleanup_databases),
        )
        async for engine, conn in fixture:
            sqlalchemy.register_redshift_behavior(engine.sync_engine)
            yield conn

    if async_:
        return asyncio_fixture(_async, scope=scope)
    return _sync
