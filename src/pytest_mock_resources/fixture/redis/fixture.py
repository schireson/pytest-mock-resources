from dataclasses import dataclass
from typing import Optional

import pytest
import redis

from pytest_mock_resources.dictable import DictableCredentials
from pytest_mock_resources.urls import render_url


@dataclass
class RedisCredentials(DictableCredentials):
    """Return as `pmr_credentials` attribute on the redis fixture."""

    host: str
    port: int
    database: int
    username: Optional[str]
    password: Optional[str]

    def as_url(self):
        """Return a stringified redis URL."""
        return render_url(
            "redis", self.host, self.port, self.database, self.username, self.password
        )

    def as_redis_kwargs(self):
        """Return the valid arguments to a redis client."""
        return {
            "host": self.host,
            "port": self.port,
            "db": self.database,
            "username": self.username,
            "password": self.password,
        }


def redis_fixture(scope="function", decode_responses: bool = False):
    @pytest.fixture(scope=scope)
    def _(request, pmr_redis_container, pmr_redis_config):
        database_number = 0
        if hasattr(request.config, "workerinput"):
            worker_input = request.config.workerinput
            worker_id = worker_input["workerid"]  # For example "gw0".
            database_number = int(worker_id[2:])

        if database_number >= 16:
            raise ValueError(
                "The redis fixture currently only supports up to 16 parallel executions"
            )

        db = redis.Redis(
            host=pmr_redis_config.host,
            port=pmr_redis_config.port,
            db=database_number,
            decode_responses=decode_responses or pmr_redis_config.decode_responses,
        )
        db.flushdb()

        db.pmr_credentials = RedisCredentials(
            host=pmr_redis_config.host,
            port=pmr_redis_config.port,
            database=database_number,
            username=None,
            password=None,
        )
        return db

    return _
