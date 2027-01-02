from pytest_mock_resources import redis_fixture

redis = redis_fixture()


def test_set(redis):
    redis.set("foo", "bar")
    value = redis.get("foo").decode("utf-8")
    assert value == "bar"


def test_append(redis):
    redis.set("foo", "bar")
    redis.append("foo", "baz")
    value = redis.get("foo").decode("utf-8")
    assert value == "barbaz"


def test_int_operations(redis):
    redis.set("foo", 1)
    redis.incr("foo")
    value = int(redis.get("foo").decode("utf-8"))
    assert value == 2

    redis.decr("foo")
    value = int(redis.get("foo").decode("utf-8"))
    assert value == 1

    redis.incrby("foo", 4)
    value = int(redis.get("foo").decode("utf-8"))
    assert value == 5

    redis.decrby("foo", 3)
    value = int(redis.get("foo").decode("utf-8"))
    assert value == 2


def test_float_operations(redis):
    redis.set("foo", 1.2)
    value = float(redis.get("foo").decode("utf-8"))
    assert value == 1.2

    redis.incrbyfloat("foo", 4.1)
    value = float(redis.get("foo").decode("utf-8"))
    assert value == 5.3

    redis.incrbyfloat("foo", -3.1)
    value = float(redis.get("foo").decode("utf-8"))
    assert value == 2.2


def test_multiple_keys(redis):
    test_mapping = {"foo": "bar", "baz": 1, "flo": 1.2}
    redis.mset(test_mapping)
    assert redis.get("foo").decode("utf-8") == "bar"
    assert int(redis.get("baz").decode("utf-8")) == 1
    assert float(redis.get("flo").decode("utf-8")) == 1.2


def test_querries(redis):
    test_mapping = {"foo1": "bar1", "foo2": "bar2", "flo": "flo"}
    redis.mset(test_mapping)
    foo_keys = redis.keys("foo*")
    assert b"foo1" in foo_keys
    assert b"foo2" in foo_keys
    assert b"flo" not in foo_keys
