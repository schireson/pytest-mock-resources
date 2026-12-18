import pytest
import redis

from pytest_mock_resources.companions import companion_value, with_companions
from pytest_mock_resources.fixture.redis.config import RedisConfig, RedisCredentials


def redis_fixture(scope="function", decode_responses: bool = False):
    @pytest.fixture(scope=scope)
    def credentials(*_, request, pmr_redis_container):
        return _create_clean_database(request, pmr_redis_container)

    @pytest.fixture(scope=scope)
    def client(*_, request, pmr_redis_container):
        credentials = companion_value(
            request,
            "credentials",
            lambda: _create_clean_database(request, pmr_redis_container),
        )

        db = redis.Redis(
            **credentials.as_redis_kwargs(),
            decode_responses=decode_responses or pmr_redis_container.decode_responses,
        )

        db.pmr_credentials = credentials
        return db

    return with_companions(client, scope=scope, credentials=credentials)


def _create_clean_database(request, config: RedisConfig) -> RedisCredentials:
    database_number = 0
    if hasattr(request.config, "workerinput"):
        worker_input = request.config.workerinput
        worker_id = worker_input["workerid"]  # For example "gw0".
        database_number = int(worker_id[2:])

    if database_number >= 16:
        raise ValueError("The redis fixture currently only supports up to 16 parallel executions")

    credentials = config.credentials(database_number)
    redis.Redis(**credentials.as_redis_kwargs()).flushdb()
    return credentials
