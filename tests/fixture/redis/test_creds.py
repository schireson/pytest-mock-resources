from dataclasses import dataclass
from typing import Any

import pytest

from pytest_mock_resources.fixture.redis.config import RedisCredentials


@pytest.mark.parametrize(
    "credentials,url",
    [
        (
            RedisCredentials("localhost", 6379, 3, None, None),
            "redis://localhost:6379/3",
        ),
        (
            RedisCredentials("localhost", 6379, 0, "user", "p@ss/word"),
            "redis://user:p%40ss%2Fword@localhost:6379/0",
        ),
        (
            RedisCredentials("localhost", 6379, 0, None, "secret"),
            "redis://:secret@localhost:6379/0",
        ),
    ],
)
def test_as_url(credentials, url):
    assert credentials.as_url() == url


def test_credentials_are_dictable():
    credentials = RedisCredentials("localhost", 6379, 1, None, None)
    assert dict(credentials) == {
        "host": "localhost",
        "port": 6379,
        "database": 1,
        "username": None,
        "password": None,
    }


def test_redis_credentials_from_client():
    @dataclass
    class Pool:
        connection_kwargs: Any

    @dataclass
    class Client:
        connection_pool: Pool

    client = Client(Pool({"host": "h", "port": 1, "db": 2, "username": "u", "password": "p"}))
    assert RedisCredentials.from_client(client) == RedisCredentials("h", 1, 2, "u", "p")
