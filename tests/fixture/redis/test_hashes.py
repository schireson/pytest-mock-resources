from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def _hash_setup(redis):
    redis.hset("user", "name", "foo")
    redis.hset("user", "age", 30)


def test_hset(redis):
    _hash_setup(redis)
    user = redis.hgetall("user")
    assert user == {b"name": b"foo", b"age": b"30"}


def test_hash_operations(redis):
    _hash_setup(redis)
    assert redis.hexists("user", "name")
    assert redis.hexists("user", "age")

    keys = redis.hkeys("user")
    assert keys == [b"name", b"age"]

    len = redis.hlen("user")
    assert len == 2

    vals = redis.hvals("user")
    assert vals == [b"foo", b"30"]
