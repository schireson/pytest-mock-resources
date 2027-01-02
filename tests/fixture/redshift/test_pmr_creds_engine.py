from pytest_mock_resources import redshift_fixture
from tests.utils import verify_relational

redshift = redshift_fixture()


def test_redshift_pmr_credentials(redshift):
    credentials = redshift.pmr_credentials
    verify_relational(redshift, credentials)
