from pytest_mock_resources import mysql_fixture
from tests.utils import verify_relational

mysql = mysql_fixture()


def test_mysql_pmr_credentials(mysql):
    credentials = mysql.pmr_credentials
    verify_relational(mysql, credentials)
