from pytest_mock_resources import Credentials, sqlite_fixture

sqlite = sqlite_fixture()


def test_the_sqlite_fixture_credentials_are_derived_from_its_engine(sqlite):
    assert sqlite.pmr_credentials == Credentials.from_connection(sqlite)
    assert sqlite.pmr_credentials.drivername.startswith("sqlite")
