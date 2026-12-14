from typing import Optional

import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.base import config_fixture, Scope
from pytest_mock_resources.fixture.mysql.config import MysqlConfig


def mysql_config_fixture(
    config: Optional[MysqlConfig] = None, *, scope: Scope = "session", **config_kwargs
):
    """Create a fixture for a :class:`MysqlConfig`, built from the given keyword arguments.

    This is only suitable when the config is entirely static.

    Arguments:
        config: An optional base :class:`MysqlConfig`, which any keyword arguments are applied on top of.
        scope: The scope of the fixture. Defaults to "session".
        **config_kwargs: Keyword arguments forwarded to the config class.

    Examples:
        >>> pmr_mysql_config = mysql_config_fixture(scope="session", version="1")

    is exactly equivalent to

    >>> @pytest.fixture(scope="session")
    ... def pmr_mysql_config():
    ...     return MysqlConfig(version="1").resolve()
    """
    return config_fixture(MysqlConfig, config, scope=scope, **config_kwargs)


@pytest.fixture(scope="session")
def pmr_mysql_container(pytestconfig, pmr_mysql_config):
    yield from get_container(pytestconfig, pmr_mysql_config, interval=1, retries=60)


pmr_mysql_config = mysql_config_fixture()
