import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.moto.config import MotoConfig


@pytest.fixture(scope="session")
def pmr_moto_config():
    """Override this fixture with a :class:`MotoConfig` instance to specify different defaults.

    Examples:
        >>> @pytest.fixture(scope='session')
        ... def pmr_moto_config():
        ...     return MotoConfig(image="motoserver/moto:latest")
    """
    return MotoConfig().resolve()


@pytest.fixture(scope="session")
def pmr_moto_container(pytestconfig, pmr_moto_config):
    yield from get_container(pytestconfig, pmr_moto_config)
