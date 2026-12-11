from typing import Optional

import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.base import Scope
from pytest_mock_resources.fixture.postgres.config import PostgresConfig


def create_postgres_config_fixture(
    config: Optional[PostgresConfig] = None, *, scope: Scope = "session"
):
    """Create a fixture for a :class:`PostgresConfig` instance.

    Arguments:
        config: A postgres configuration instance to use as the default.
        scope: The scope of the fixture. Defaults to "session".

    >>> pmr_postgres_config = create_postgres_config_fixture(PostgresConfig(), scope="session")

    is exactly equivalent to

    >>> @pytest.fixture(scope="session")
    ... def pmr_postgres_config():
    ...    return PostgresConfig().resolve()
    """
    if config is None:
        config = PostgresConfig().resolve()

    @pytest.fixture(scope=scope)
    def fixture():
        """Override this fixture with a :class:`PostgresConfig` instance to specify different defaults.

        Examples:
            >>> @pytest.fixture(scope='session')
            ... def pmr_postgres_config():
            ...     return PostgresConfig(image="postgres:9.6.10", root_database="foo")
        """
        return config

    return fixture


def create_postgres_container_fixture(
    *, config: Optional[PostgresConfig] = None, scope: Scope = "session"
):
    """Create a fixture for the underlying postgres container.

    This fixture factory is primarily useful as a mechanism to adjust the container's fixture scope,
    which would only otherwise be possible by inlining the default fixture's source implementation.

    Examples:
        >>> pmr_postgres_container = create_postgres_container_fixture(scope="function")

    Arguments:
        config: A postgres configuration instance to use as the default. When left unspecified, defaults
            to the `pmr_postgres_config` fixture.
        scope: The scope of the fixture. Defaults to "session".
    """

    @pytest.fixture(scope=scope)
    def fixture(pytestconfig, pmr_postgres_config: PostgresConfig):
        postgres_config = config or pmr_postgres_config
        yield from get_container(pytestconfig, postgres_config)

    return fixture


pmr_postgres_config = create_postgres_config_fixture()
pmr_postgres_container = create_postgres_container_fixture()
