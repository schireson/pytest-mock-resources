from pytest_mock_resources import redis_fixture


def insert_into_friends(client):
    client.sadd("friends:leto", "ghanima")
    client.sadd("friends:leto", "duncan")
    client.sadd("friends:paul", "duncan", "gurney")


redis = redis_fixture()


def test_insert_into_friends(redis):
    insert_into_friends(redis)

    assert redis.smembers("friends:leto") == {b"duncan", b"ghanima"}
    assert redis.smembers("friends:paul") == {b"gurney", b"duncan"}
