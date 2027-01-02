from pytest_mock_resources import mssql_fixture
from tests.utils import verify_relational

mssql = mssql_fixture(session=True)


def test_mssql_session_pmr_credentials(mssql):
    credentials = mssql.pmr_credentials
    verify_relational(mssql, credentials, session=True)
