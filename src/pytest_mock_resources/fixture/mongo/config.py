from dataclasses import dataclass, field
from typing import Any, ClassVar, Mapping, Optional

from pytest_mock_resources.config import DockerContainerConfig, UNSET
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.dictable import DictableCredentials
from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.urls import render_url


@dataclass
class MongoCredentials(DictableCredentials):
    """Return as `pmr_credentials` attribute on the mongo fixture."""

    host: Optional[str]
    port: Optional[int]
    database: str
    username: Optional[str]
    password: Optional[str] = field(repr=False)

    def as_url(self):
        """Return a stringified mongo URL."""
        return render_url(
            "mongodb", self.host, self.port, self.database, self.username, self.password
        )

    def as_mongo_kwargs(self):
        """Return the valid arguments to a mongo client."""
        return {
            "host": self.host,
            "port": self.port,
            "username": self.username,
            "password": self.password,
            "authSource": self.database,
        }


@dataclass
class MongoConfig(DockerContainerConfig):
    """Define the configuration object for mongo.

    Args:
        image (str): The docker image:tag specifier to use for mongo containers.
            Defaults to the image of the given :code:`version`.
        version (str): The tag of the default image to use (when :code:`image` is not specified).
            Defaults to :code:`"3.6"`.
        host (str): The hostname under which a mounted port will be available.
            Defaults to :code:`"localhost"`.
        port (int): The port to bind the container to.
            Defaults to :code:`28017`.
        ci_port (int): The port to bind the container to when a CI environment is detected.
            Defaults to :code:`27017`.
        root_database (str): The name of the root mongo database to create.
            Defaults to :code:`"dev-mongo"`.
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`. Useful for flags
            that are not otherwise exposed by PMR, such as :code:`memory`,
            :code:`cpus`, :code:`labels`, or :code:`platform`.
            Defaults to :code:`{}`. PMR-managed kwargs (ports, env, name,
            detach, remove) override any conflicting entries.
    """

    name = "mongo"
    container_port = 27017
    image_template = "mongo:{version}"

    defaults: ClassVar[Mapping[str, Any]] = {
        "version": "3.6",
        "port": 28017,
        "ci_port": 27017,
        "root_database": "dev-mongo",
    }

    root_database: Optional[str] = UNSET

    def credentials(
        self,
        database: str,
        *,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ) -> MongoCredentials:
        """Produce the credentials for a database of this (resolved) config's server."""
        return MongoCredentials(
            host=self.host,
            port=self.port,
            database=database,
            username=username,
            password=password,
        )

    def check_fn(self):
        with require_extra(pymongo="mongo"):
            import pymongo

        try:
            client = pymongo.MongoClient(self.host, self.port, timeoutMS=1000)
            db = client[self.root_database]
            db.command("ismaster")
        except pymongo.errors.PyMongoError:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed MongoDB test container via given config: {self}"
            )
