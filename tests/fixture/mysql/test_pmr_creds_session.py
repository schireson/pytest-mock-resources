from pytest_mock_resources import mysql_fixture
from tests.utils import verify_relational

mysql = mysql_fixture(session=True)


def test_mysql_session_pmr_credentials(mysql):
    credentials = mysql.pmr_credentials
    verify_relational(mysql, credentials, session=True)
