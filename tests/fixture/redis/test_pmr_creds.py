from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def test_redis_pmr_credentials(redis):
    assert redis.pmr_credentials
