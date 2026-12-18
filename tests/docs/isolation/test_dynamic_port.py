from sqlalchemy import text

from pytest_mock_resources import (
    postgres_config_fixture,
    postgres_container_fixture,
    postgres_fixture,
    PostgresConfig,
)

# `port=None` picks an unused port at runtime, instead of the fixed default.
pmr_postgres_config = postgres_config_fixture(scope="module", port=None)

# Normally the (session scoped) default container fixture is used. It is module scoped here only
# so this example does not depend on whether an earlier test already started the container.
pmr_postgres_container = postgres_container_fixture(scope="module")

db = postgres_fixture()


def test_uses_its_own_container(pmr_postgres_container, db):
    assert pmr_postgres_container.port not in (None, PostgresConfig.defaults["port"])

    with db.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1
