from pytest_mock_resources import postgres_fixture
from tests.utils import verify_relational

pg = postgres_fixture(session=True)


def test_postgres_session_pmr_credentials(pg):
    credentials = pg.pmr_credentials
    verify_relational(pg, credentials, session=True)
