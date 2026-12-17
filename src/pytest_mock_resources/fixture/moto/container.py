from typing import Optional

import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.base import config_fixture, Scope
from pytest_mock_resources.fixture.moto.config import MotoConfig


def moto_config_fixture(
    config: Optional[MotoConfig] = None, *, scope: Scope = "session", **config_kwargs
):
    """Create a fixture for a :class:`MotoConfig`, built from the given keyword arguments.

    This is only suitable when the config is entirely static.

    Arguments:
        config: An optional base :class:`MotoConfig`, which any keyword arguments are applied on top of.
        scope: The scope of the fixture. Defaults to "session".
        **config_kwargs: Keyword arguments forwarded to the config class.

    Examples:
        >>> pmr_moto_config = moto_config_fixture(scope="session", version="1")

    is exactly equivalent to

    >>> @pytest.fixture(scope="session")
    ... def pmr_moto_config():
    ...     return MotoConfig(version="1").resolve()
    """
    return config_fixture(MotoConfig, config, scope=scope, **config_kwargs)


@pytest.fixture(scope="session")
def pmr_moto_container(pytestconfig, pmr_moto_config):
    yield from get_container(pytestconfig, pmr_moto_config)


pmr_moto_config = moto_config_fixture()
