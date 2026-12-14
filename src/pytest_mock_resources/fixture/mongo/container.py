from typing import Optional

import pytest

from pytest_mock_resources.container import get_container
from pytest_mock_resources.fixture.base import config_fixture, Scope
from pytest_mock_resources.fixture.mongo.config import MongoConfig


def mongo_config_fixture(
    config: Optional[MongoConfig] = None, *, scope: Scope = "session", **config_kwargs
):
    """Create a fixture for a :class:`MongoConfig`, built from the given keyword arguments.

    This is only suitable when the config is entirely static.

    Arguments:
        config: An optional base :class:`MongoConfig`, which any keyword arguments are applied on top of.
        scope: The scope of the fixture. Defaults to "session".
        **config_kwargs: Keyword arguments forwarded to the config class.

    Examples:
        >>> pmr_mongo_config = mongo_config_fixture(scope="session", version="1")

    is exactly equivalent to

    >>> @pytest.fixture(scope="session")
    ... def pmr_mongo_config():
    ...     return MongoConfig(version="1").resolve()
    """
    return config_fixture(MongoConfig, config, scope=scope, **config_kwargs)


@pytest.fixture(scope="session")
def pmr_mongo_container(pytestconfig, pmr_mongo_config):
    yield from get_container(pytestconfig, pmr_mongo_config)


pmr_mongo_config = mongo_config_fixture()
