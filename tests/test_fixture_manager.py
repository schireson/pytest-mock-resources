from pytest_mock_resources import StaticStatements
from pytest_mock_resources.fixture.postgres.fixture import create_fixture_manager

STATIC = StaticStatements("SELECT 1")


def test_a_template_database_runs_the_static_actions_only_once():
    manager = create_fixture_manager(
        ordered_actions=(STATIC,), session=None, tables=None, fixture_id="template"
    )

    assert list(manager.static_actions) == []


def test_without_a_template_database_the_static_actions_run_every_time():
    manager = create_fixture_manager(
        ordered_actions=(STATIC,), session=None, tables=None, fixture_id=None
    )

    assert list(manager.static_actions) == [STATIC]


def test_the_manager_does_not_need_a_database():
    manager = create_fixture_manager(
        ordered_actions=(), session=True, tables=None, actions_share_transaction=True
    )

    assert manager.session is True
    assert manager.actions_share_transaction is True
