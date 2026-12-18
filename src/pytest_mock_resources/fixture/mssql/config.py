from dataclasses import dataclass, field
from typing import Any, ClassVar, Mapping, Optional

from pytest_mock_resources.config import DockerContainerConfig, UNSET
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.creds import Credentials
from pytest_mock_resources.extras import require_extra


@dataclass
class MssqlConfig(DockerContainerConfig):
    """Define the configuration object for SQL Server.

    Args:
        image (str): The docker image:tag specifier to use for SQL Server containers.
            Defaults to the image of the given :code:`version`.
        version (str): The tag of the default image to use (when :code:`image` is not specified).
            Defaults to :code:`"2025-latest"`.
        host (str): The hostname under which a mounted port will be available.
            Defaults to :code:`"localhost"`.
        port (int): The port to bind the container to.
            Defaults to :code:`1533`.
        ci_port (int): The port to bind the container to when a CI environment is detected.
            Defaults to :code:`1433`.
        username (str): The login PMR connects with.
            Defaults to :code:`"sa"`.
        password (str): The password of the :code:`sa` login. SQL Server refuses to start
            unless it meets its password complexity policy.
            Defaults to :code:`"Pmr-Passw0rd"`.
        root_database (str): The database PMR connects to in order to administer the server.
            Defaults to :code:`"master"`.
        drivername (str): The sqlalchemy driver to use
            Defaults to :code:`"mssql+pymssql"`.
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`.
            Defaults to :code:`{}`.
    """

    name = "mssql"
    container_port = 1433
    image_template = "mcr.microsoft.com/mssql/server:{version}"
    defaults: ClassVar[Mapping[str, Any]] = {
        "version": "2025-latest",
        "port": 1533,
        "ci_port": 1433,
        "username": "sa",
        "password": "Pmr-Passw0rd",
        "drivername": "mssql+pymssql",
        "root_database": "master",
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
            "ACCEPT_EULA": "Y",
            "MSSQL_SA_PASSWORD": self.password,
        }

    def check_fn(self):
        with require_extra(sqlalchemy="sqlalchemy", pymssql="mssql"):
            import sqlalchemy.exc

            from pytest_mock_resources.fixture.mssql.fixture import connect

        try:
            engine = connect(self.credentials(self.root_database))
        except sqlalchemy.exc.OperationalError:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed SQL Server test container via given config: {self}"
            )
        engine.dispose()
