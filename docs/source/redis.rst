Redis
=====

Users can test Redis dependent code using the `redis_fixture`.

.. autofunction:: pytest_mock_resources.redis_fixture

Consider the following example:

.. code-block:: python

    # src/some_module.py

    def insert_into_friends(redis_client):
        redis_client.sadd("friends:leto", "ghanima")
        redis_client.sadd("friends:leto", "duncan")
        redis_client.sadd("friends:paul", "duncan")
        redis_client.sadd("friends:paul", "gurney")

A user can test this as follows:

.. code-block:: python

    # tests/some_test.py

    from pytest_mock_resources import redis_fixture
    from some_module import insert_into_friends

    redis = redis_fixture()

    def test_insert_into_friends(redis):
        insert_into_friends(redis)

        friends_leto = redis.smembers("friends:leto")
        friends_paul = redis.smembers("friends:paul")

        assert friends_leto == {b"duncan", b"ghanima"}
        assert friends_paul == {b"gurney", b"duncan"}


Manual Client Creation
----------------------

Every redis fixture also defines a companion :code:`<fixture name>_credentials` fixture, which provides
the (typed) credentials of the fixture's database, without anything being attached to the fixture's
value. Request it like any other fixture:

.. code-block:: python

    # tests/some_test.py

    from redis import Redis

    from pytest_mock_resources import redis_fixture

    redis = redis_fixture()


    def test_create_custom_connection(redis, redis_credentials):
        client = Redis(**redis_credentials.as_redis_kwargs())
        client.set("foo", "bar")
        client.append("foo", "baz")
        value = client.get("foo").decode("utf-8")
        assert value == "barbaz"

The companion is added alongside the fixture, so it is available for fixtures defined at the module
level of a test module or :code:`conftest.py`. Each fixture has its own. If a fixture of that name already exists, it is left alone, and the companion is not available under that name.

.. note::

   The :code:`pmr_credentials` attribute of the yielded client is deprecated in favor of the
   companion fixture.
