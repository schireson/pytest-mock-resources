from typing import ClassVar, Iterable

from pytest_mock_resources.config import DockerContainerConfig, fallback
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.extras import require_extra


class MongoConfig(DockerContainerConfig):
    """Define the configuration object for mongo.

    Args:
        image (str): The docker image:tag specifier to use for mongo containers.
            Defaults to :code:`"mongo:3.6"`.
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

    _fields: ClassVar[Iterable] = {
        "image",
        "host",
        "port",
        "ci_port",
        "root_database",
        "container_args",
    }
    _fields_defaults: ClassVar[dict] = {
        "image": "mongo:3.6",
        "port": 28017,
        "ci_port": 27017,
        "root_database": "dev-mongo",
    }

    @fallback
    def root_database(self):
        raise NotImplementedError()

    def ports(self):
        return {27017: self.port}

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
