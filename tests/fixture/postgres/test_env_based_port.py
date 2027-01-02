from pytest_mock_resources import postgres_fixture, PostgresConfig

pg = postgres_fixture()


def test_check_fn_env_based_port(pg):
    """Assert check_fn functions with non-int port."""
    creds = pg.pmr_credentials
    config = PostgresConfig(host=creds.host, port=str(creds.port))
    config.check_fn()
