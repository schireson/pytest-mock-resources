from typing import ClassVar, Iterable

from pytest_mock_resources.config import DockerContainerConfig, fallback
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.extras import require_extra


class MysqlConfig(DockerContainerConfig):
    """Define the configuration object for MySql.

    Args:
        image (str): The docker image:tag specifier to use for mysql containers.
            Defaults to :code:`"mysql:5.6"`.
        host (str): The hostname under which a mounted port will be available.
            Defaults to :code:`"localhost"`.
        port (int): The port to bind the container to.
            Defaults to :code:`5532`.
        ci_port (int): The port to bind the container to when a CI environment is detected.
            Defaults to :code:`5432`.
        username (str): The username of the root user
            Defaults to :code:`"user"`.
        password (str): The password of the root password
            Defaults to :code:`"password"`.
        root_database (str): The name of the root database to create.
            Defaults to :code:`"dev"`.
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`. Useful for flags
            that are not otherwise exposed by PMR, such as :code:`memory`,
            :code:`cpus`, :code:`labels`, or :code:`platform`.
            Defaults to :code:`{}`. PMR-managed kwargs (ports, env, name,
            detach, remove) override any conflicting entries.
    """

    name = "mysql"
    _fields: ClassVar[Iterable] = {
        "image",
        "host",
        "port",
        "ci_port",
        "username",
        "password",
        "root_database",
        "container_args",
    }
    _fields_defaults: ClassVar[dict] = {
        "image": "mysql:5.6",
        "port": 3406,
        "ci_port": 3306,
        # XXX: For now, username is disabled/ignored. We need root access for PMR
        #      internals.
        "username": "root",
        "password": "password",
        "root_database": "dev",
    }

    @fallback
    def username(self):
        raise NotImplementedError()

    @fallback
    def password(self):
        raise NotImplementedError()

    @fallback
    def root_database(self):
        raise NotImplementedError()

    def ports(self):
        return {3306: self.port}

    def environment(self):
        return {
            "MYSQL_DATABASE": self.root_database,
            "MYSQL_ROOT_PASSWORD": self.password,
        }

    def check_fn(self):
        with require_extra(sqlalchemy="sqlalchemy"):
            import sqlalchemy.exc

            from pytest_mock_resources.fixture.mysql.fixture import get_sqlalchemy_engine

        try:
            get_sqlalchemy_engine(self, self.root_database)
        except sqlalchemy.exc.OperationalError:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed MySQL test container via given config: {self}"
            )
