import copy

import pytest
from sqlalchemy import text

from pytest_mock_resources import create_mssql_fixture
from pytest_mock_resources.container.mssql import get_sqlalchemy_engine
from pytest_mock_resources.fixture import mssql as mssql_fixture
from pytest_mock_resources.fixture.base import DatabaseDropWarning
from pytest_mock_resources.fixture.mssql import _create_clean_database, _sync_fixture

mssql_default = create_mssql_fixture()
mssql_disabled = create_mssql_fixture(cleanup_databases=False)

MANAGER_KWARGS = {
    "dynamic_actions": (),
    "tables": None,
    "session": None,
}


def test_database_is_dropped_when_enabled(pmr_mssql_container, pmr_mssql_config):
    fixture = _sync_fixture(pmr_mssql_config, MANAGER_KWARGS, {}, cleanup_databases=True)
    engine, _ = next(fixture)
    database_name = engine.url.database
    assert database_name in list_databases(pmr_mssql_config)

    fixture.close()

    assert database_name not in list_databases(pmr_mssql_config)


def test_database_is_dropped_after_test_failure(pmr_mssql_container, pmr_mssql_config):
    fixture = _sync_fixture(pmr_mssql_config, MANAGER_KWARGS, {}, cleanup_databases=True)
    engine, _ = next(fixture)
    database_name = engine.url.database

    with pytest.raises(AssertionError, match="test failed"):
        fixture.throw(AssertionError("test failed"))

    assert database_name not in list_databases(pmr_mssql_config)


def test_database_is_dropped_with_leaked_connection(pmr_mssql_container, pmr_mssql_config):
    fixture = _sync_fixture(pmr_mssql_config, MANAGER_KWARGS, {}, cleanup_databases=True)
    engine, _ = next(fixture)
    database_name = engine.url.database
    leaked_engine = get_sqlalchemy_engine(pmr_mssql_config, database_name)
    leaked_conn = leaked_engine.connect()

    fixture.close()

    assert database_name not in list_databases(pmr_mssql_config)
    leaked_conn.invalidate()
    leaked_engine.dispose()


def test_already_dropped_database_is_ignored(pmr_mssql_container, pmr_mssql_config):
    fixture = _sync_fixture(pmr_mssql_config, MANAGER_KWARGS, {}, cleanup_databases=True)
    engine, _ = next(fixture)
    database_name = engine.url.database
    engine.dispose()
    drop_database(pmr_mssql_config, database_name)

    fixture.close()

    assert database_name not in list_databases(pmr_mssql_config)


def test_no_database_is_left_behind_when_an_action_is_invalid(
    pmr_mssql_container, pmr_mssql_config, monkeypatch
):
    created = []

    def record_created_database(config):
        database_name = _create_clean_database(config)
        created.append(database_name)
        return database_name

    monkeypatch.setattr(mssql_fixture, "_create_clean_database", record_created_database)
    fixture = _sync_fixture(
        pmr_mssql_config, dict(MANAGER_KWARGS, dynamic_actions=(42,)), {}, cleanup_databases=True
    )

    with pytest.raises(ValueError, match="`42` invalid"):
        next(fixture)

    assert set(list_databases(pmr_mssql_config)).isdisjoint(created)


def test_drop_failure_warns_with_database_name(pmr_mssql_container, pmr_mssql_config):
    unreachable_config = copy.copy(pmr_mssql_config)
    fixture = _sync_fixture(unreachable_config, MANAGER_KWARGS, {}, cleanup_databases=True)
    engine, _ = next(fixture)
    database_name = engine.url.database
    unreachable_config.set("root_database", "pmr_missing_root_database")

    with pytest.warns(DatabaseDropWarning) as warning_records:
        fixture.close()

    assert len(warning_records) == 1
    message = str(warning_records[0].message)
    assert message.startswith(f"Failed to drop database '{database_name}' at fixture teardown: ")
    assert database_name in list_databases(pmr_mssql_config)
    drop_database(pmr_mssql_config, database_name)


def test_database_is_dropped_by_default(assert_databases_dropped, mssql_default):
    assert_databases_dropped.append(mssql_default.url.database)


def test_database_is_kept_when_fixture_disables_it(assert_databases_kept, mssql_disabled):
    assert_databases_kept.append(mssql_disabled.url.database)


# NOTE: Fixtures are torn down in reverse order of setup. The tests above request these fixtures
#       before the mssql fixture, so their teardown runs after the mssql database is handled.
@pytest.fixture
def assert_databases_dropped(pmr_mssql_container, pmr_mssql_config):
    database_names = []

    yield database_names

    assert len(database_names) == 1
    assert set(list_databases(pmr_mssql_config)).isdisjoint(database_names)


def list_databases(config):
    engine = get_sqlalchemy_engine(config, config.root_database)
    with engine.connect() as conn:
        names = [row[0] for row in conn.execute(text("SELECT name FROM sys.databases"))]
    engine.dispose()
    return names


@pytest.fixture
def assert_databases_kept(pmr_mssql_container, pmr_mssql_config):
    database_names = []

    yield database_names

    assert len(database_names) == 1
    assert set(list_databases(pmr_mssql_config)).issuperset(database_names)
    drop_database(pmr_mssql_config, database_names[0])


def drop_database(config, database_name):
    engine = get_sqlalchemy_engine(config, config.root_database, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE [{database_name}]"))
    engine.dispose()
