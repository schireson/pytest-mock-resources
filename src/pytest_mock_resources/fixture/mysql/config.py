from dataclasses import dataclass, field
from typing import Any, ClassVar, Mapping, Optional

from pytest_mock_resources.config import DockerContainerConfig, UNSET
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.creds import Credentials
from pytest_mock_resources.extras import require_extra


@dataclass
class MysqlConfig(DockerContainerConfig):
    """Define the configuration object for MySql.

    Args:
        image (str): The docker image:tag specifier to use for mysql containers.
            Defaults to the image of the given :code:`version`.
        version (str): The tag of the default image to use (when :code:`image` is not specified).
            Defaults to :code:`"5.6"`.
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
        drivername (str): The sqlalchemy driver to use
            Defaults to :code:`"mysql+pymysql"`.
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`. Useful for flags
            that are not otherwise exposed by PMR, such as :code:`memory`,
            :code:`cpus`, :code:`labels`, or :code:`platform`.
            Defaults to :code:`{}`. PMR-managed kwargs (ports, env, name,
            detach, remove) override any conflicting entries.
    """

    name = "mysql"
    container_port = 3306
    image_template = "mysql:{version}"
    defaults: ClassVar[Mapping[str, Any]] = {
        "version": "5.6",
        "port": 3406,
        "ci_port": 3306,
        # XXX: For now, username is disabled/ignored. We need root access for PMR
        #      internals.
        "username": "root",
        "password": "password",
        "drivername": "mysql+pymysql",
        "root_database": "dev",
    }

    username: Optional[str] = UNSET
    password: Optional[str] = field(default=UNSET, repr=False)
    root_database: Optional[str] = UNSET
    drivername: str = UNSET

    def credentials(self, database: str) -> Credentials:
        """Produce the credentials for a database of this (resolved) config's server."""
        return Credentials(
            drivername=self.drivername,
            host=self.host,
            port=self.port,
            database=database,
            username=self.username,
            password=self.password,
        )

    def environment(self):
        return {
            "MYSQL_DATABASE": self.root_database,
            "MYSQL_ROOT_PASSWORD": self.password,
        }

    def check_fn(self):
        with require_extra(sqlalchemy="sqlalchemy"):
            import sqlalchemy.exc

            from pytest_mock_resources.fixture.mysql.fixture import connect

        try:
            connect(self.credentials(self.root_database))
        except sqlalchemy.exc.OperationalError:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed MySQL test container via given config: {self}"
            )
