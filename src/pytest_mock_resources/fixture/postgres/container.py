from typing import Optional

import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.base import config_fixture, Scope
from pytest_mock_resources.fixture.postgres.config import PostgresConfig


def postgres_config_fixture(
    config: Optional[PostgresConfig] = None, *, scope: Scope = "session", **config_kwargs
):
    """Create a fixture for a :class:`PostgresConfig`, built from the given keyword arguments.

    This is only suitable when the config is entirely static.

    Arguments:
        config: An optional base :class:`PostgresConfig`, which any keyword arguments are applied on top of.
        scope: The scope of the fixture. Defaults to "session".
        **config_kwargs: Keyword arguments forwarded to the config class.

    Examples:
        >>> pmr_postgres_config = postgres_config_fixture(scope="session", version="16")

    is exactly equivalent to

    >>> @pytest.fixture(scope="session")
    ... def pmr_postgres_config():
    ...     return PostgresConfig(version="16").resolve()
    """
    return config_fixture(PostgresConfig, config, scope=scope, **config_kwargs)


# The original name of the factory, retained for backwards compatibility.
create_postgres_config_fixture = postgres_config_fixture


def postgres_container_fixture(
    *, config: Optional[PostgresConfig] = None, scope: Scope = "session"
):
    """Create a fixture for the underlying postgres container.

    This fixture factory is primarily useful as a mechanism to adjust the container's fixture scope,
    which would only otherwise be possible by inlining the default fixture's source implementation.

    Examples:
        >>> pmr_postgres_container = postgres_container_fixture(scope="function")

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


pmr_postgres_config = postgres_config_fixture()
# Backwards compatible name.
create_postgres_container_fixture = postgres_container_fixture

pmr_postgres_container = postgres_container_fixture()
