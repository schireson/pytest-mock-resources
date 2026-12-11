from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.redis.config import RedisConfig
from pytest_mock_resources.fixture.redis.container import (
    pmr_redis_config,
    pmr_redis_container,
    redis_config_fixture,
)

__all__ = [
    "RedisConfig",
    "redis_fixture",
    "create_redis_fixture",
    "redis_config_fixture",
    "pmr_redis_config",
    "pmr_redis_container",
]


def redis_fixture(scope="function", decode_responses: bool = False):
    """Produce a Redis fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    database server.

    .. note::

       If running tests in parallel, the implementation fans out to different redis "database"s,
       up to a 16 (which is the default container fixed limit). This means you can only run
       up to 16 simultaneous tests.

       Additionally, any calls to `flushall` or any other cross-database calls **will** still
       represent cross-test state.

       Finally, the above notes are purely describing the current implementation, and should not
       be assumed. In the future, the current database selection mechanism may change, or
       databases may not be used altogether.

    Args:
        scope (str): The scope of the fixture can be specified by the user, defaults to "function".
        decode_responses (bool): Whether to decode the responses from redis.

    Raises:
        KeyError: If any additional arguments are provided to the function than what is necessary.
    """
    with require_extra(redis="redis"):
        from pytest_mock_resources.fixture.redis.fixture import redis_fixture as impl

    return impl(scope=scope, decode_responses=decode_responses)


# Backwards compatible name.
create_redis_fixture = redis_fixture
