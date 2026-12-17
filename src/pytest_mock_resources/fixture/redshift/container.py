from typing import Optional

import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.base import config_fixture, Scope
from pytest_mock_resources.fixture.redshift.config import RedshiftConfig


def redshift_config_fixture(
    config: Optional[RedshiftConfig] = None, *, scope: Scope = "session", **config_kwargs
):
    """Create a fixture for a :class:`RedshiftConfig`, built from the given keyword arguments.

    This is only suitable when the config is entirely static.

    Arguments:
        config: An optional base :class:`RedshiftConfig`, which any keyword arguments are applied on top of.
        scope: The scope of the fixture. Defaults to "session".
        **config_kwargs: Keyword arguments forwarded to the config class.

    Examples:
        >>> pmr_redshift_config = redshift_config_fixture(scope="session", version="1")

    is exactly equivalent to

    >>> @pytest.fixture(scope="session")
    ... def pmr_redshift_config():
    ...     return RedshiftConfig(version="1").resolve()
    """
    return config_fixture(RedshiftConfig, config, scope=scope, **config_kwargs)


@pytest.fixture(scope="session")
def pmr_redshift_container(pytestconfig, pmr_redshift_config):
    yield from get_container(pytestconfig, pmr_redshift_config)


pmr_redshift_config = redshift_config_fixture()
