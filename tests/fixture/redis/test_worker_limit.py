from types import SimpleNamespace

import pytest

from pytest_mock_resources import RedisConfig
from pytest_mock_resources.fixture.redis.fixture import _create_clean_database


def test_more_than_16_parallel_workers_are_rejected():
    request = SimpleNamespace(config=SimpleNamespace(workerinput={"workerid": "gw16"}))

    with pytest.raises(ValueError, match="up to 16 parallel executions"):
        _create_clean_database(request, RedisConfig().resolve())
