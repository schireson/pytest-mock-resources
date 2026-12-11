from dataclasses import dataclass, field
from typing import Any, ClassVar, Mapping, Optional

from pytest_mock_resources.config import DockerContainerConfig, UNSET
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.dictable import DictableCredentials
from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.urls import render_url


@dataclass
class RedisCredentials(DictableCredentials):
    """Return as `pmr_credentials` attribute on the redis fixture."""

    host: Optional[str]
    port: Optional[int]
    database: int
    username: Optional[str]
    password: Optional[str] = field(repr=False)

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

    @classmethod
    def from_client(cls, client) -> "RedisCredentials":
        """Derive the credentials a redis client is connected with."""
        kwargs = client.connection_pool.connection_kwargs
        return cls(
            host=kwargs["host"],
            port=kwargs["port"],
            database=kwargs.get("db", 0),
            username=kwargs.get("username"),
            password=kwargs.get("password"),
        )


@dataclass
class RedisConfig(DockerContainerConfig):
    """Define the configuration object for redis.

    Args:
        image (str): The docker image:tag specifier to use for redis containers.
            Defaults to the image of the given :code:`version`.
        version (str): The tag of the default image to use (when :code:`image` is not specified).
            Defaults to :code:`"5.0.7"`.
        host (str): The hostname under which a mounted port will be available.
            Defaults to :code:`"localhost"`.
        port (int): The port to bind the container to.
            Defaults to :code:`6380`.
        ci_port (int): The port to bind the container to when a CI environment is detected.
            Defaults to :code:`6379`.
        decode_responses (bool): Whether to decode responses from the server on the client.
            Defaults to :code:`False`.
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`. Useful for flags
            that are not otherwise exposed by PMR, such as :code:`memory`,
            :code:`cpus`, :code:`labels`, or :code:`platform`.
            Defaults to :code:`{}`. PMR-managed kwargs (ports, env, name,
            detach, remove) override any conflicting entries.
    """

    name = "redis"
    container_port = 6379
    image_template = "redis:{version}"

    defaults: ClassVar[Mapping[str, Any]] = {
        "version": "5.0.7",
        "port": 6380,
        "ci_port": 6379,
        "decode_responses": False,
    }

    decode_responses: Optional[bool] = UNSET

    def credentials(self, database: int) -> RedisCredentials:
        """Produce the credentials for a database of this (resolved) config's server."""
        return RedisCredentials(
            host=self.host,
            port=self.port,
            database=database,
            username=None,
            password=None,
        )

    def check_fn(self):
        with require_extra(redis="redis"):
            import redis

        try:
            client = redis.Redis(host=self.host, port=self.port)
            client.ping()
        except redis.ConnectionError:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed Redis test container via given config: {self}"
            )
