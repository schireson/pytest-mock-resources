from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def test_basic_redis_fixture(redis):
    keys = redis.keys()
    assert keys == []
