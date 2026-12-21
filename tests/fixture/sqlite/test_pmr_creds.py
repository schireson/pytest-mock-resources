from pytest_mock_resources import sqlite_fixture

sqlite = sqlite_fixture()
sqlite_session = sqlite_fixture(session=True)


def test_sqlite_pmr_credentials(sqlite):
    assert sqlite.pmr_credentials


def test_sqlite_session_pmr_credentials(sqlite_session):
    assert sqlite_session.pmr_credentials
