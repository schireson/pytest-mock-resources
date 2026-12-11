from typing import ClassVar, Iterable

from pytest_mock_resources.config import DockerContainerConfig, fallback
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.extras import require_extra


class MssqlConfig(DockerContainerConfig):
    """Define the configuration object for SQL Server.

    Args:
        image (str): The docker image:tag specifier to use for SQL Server containers.
            Defaults to :code:`"mcr.microsoft.com/mssql/server:2025-latest"`.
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
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`.
            Defaults to :code:`{}`.
    """

    name = "mssql"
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
        "image": "mcr.microsoft.com/mssql/server:2025-latest",
        "port": 1533,
        "ci_port": 1433,
        "username": "sa",
        "password": "Pmr-Passw0rd",
        "root_database": "master",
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
        return {1433: self.port}

    def environment(self):
        return {
            "ACCEPT_EULA": "Y",
            "MSSQL_SA_PASSWORD": self.password,
        }

    def check_fn(self):
        with require_extra(sqlalchemy="sqlalchemy", pymssql="mssql"):
            import sqlalchemy.exc

            from pytest_mock_resources.fixture.mssql.fixture import get_sqlalchemy_engine

        try:
            engine = get_sqlalchemy_engine(self, self.root_database)
        except sqlalchemy.exc.OperationalError:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed SQL Server test container via given config: {self}"
            )
        engine.dispose()
