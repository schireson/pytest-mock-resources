import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.mssql.config import MssqlConfig


@pytest.fixture(scope="session")
def pmr_mssql_config():
    """Override this fixture with a :class:`MssqlConfig` instance to specify different defaults.

    Examples:
        >>> @pytest.fixture(scope='session')
        ... def pmr_mssql_config():
        ...     return MssqlConfig(image="mcr.microsoft.com/mssql/server:2019-latest")
    """
    return MssqlConfig().resolve()


@pytest.fixture(scope="session")
def pmr_mssql_container(pytestconfig, pmr_mssql_config):
    yield from get_container(pytestconfig, pmr_mssql_config, interval=1, retries=60)
