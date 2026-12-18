from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.mongo.config import MongoConfig
from pytest_mock_resources.fixture.mongo.container import (
    mongo_config_fixture,
    pmr_mongo_config,
    pmr_mongo_container,
)

__all__ = [
    "MongoConfig",
    "mongo_fixture",
    "create_mongo_fixture",
    "mongo_config_fixture",
    "pmr_mongo_config",
    "pmr_mongo_container",
]


def mongo_fixture(scope="function"):
    """Produce a mongo fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server.

    Arguments:
        scope: Passthrough pytest's fixture scope.
    """
    with require_extra(pymongo="mongo"):
        from pytest_mock_resources.fixture.mongo.fixture import mongo_fixture as impl

    return impl(scope=scope)


# Backwards compatible name.
create_mongo_fixture = mongo_fixture
