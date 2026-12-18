from dataclasses import dataclass, field
from importlib.metadata import Distribution
from typing import Any, ClassVar, Mapping, Optional

from pytest_mock_resources.config import DockerContainerConfig, UNSET
from pytest_mock_resources.container import ContainerCheckFailed
from pytest_mock_resources.creds import Credentials


@dataclass
class PostgresConfig(DockerContainerConfig):
    """Define the configuration object for postgres.

    Args:
        image (str): The docker image:tag specifier to use for postgres containers.
            Defaults to the image of the given :code:`version`.
        version (str): The tag of the default image to use (when :code:`image` is not specified).
            Defaults to :code:`"9.6.10-alpine"`.
        host (str): The hostname under which a mounted port will be available.
            Defaults to :code:`"localhost"`.
        port (int): The port to bind the container to.
            Defaults to :code:`5532`.
        ci_port (int): The port to bind the container to when a CI environment is detected.
            Defaults to :code:`5432`.
        username (str): The username of the root postgres user
            Defaults to :code:`"user"`.
        password (str): The password of the root postgres password
            Defaults to :code:`"password"`.
        root_database (str): The name of the root postgres database to create.
            Defaults to :code:`"dev"`.
        drivername (str): The sqlalchemy driver to use
            Defaults to :code:`"postgresql+psycopg2"`.
        container_args (Mapping[str, Any]): Extra keyword arguments forwarded
            to :code:`python_on_whales.DockerClient.run`. Useful for flags
            that are not otherwise exposed by PMR, such as :code:`memory`,
            :code:`cpus`, :code:`labels`, or :code:`platform`.
            Defaults to :code:`{}`. PMR-managed kwargs (ports, env, name,
            detach, remove) override any conflicting entries.
    """

    name = "postgres"
    container_port = 5432
    image_template = "postgres:{version}"
    defaults: ClassVar[Mapping[str, Any]] = {
        "version": "9.6.10-alpine",
        "port": 5532,
        "ci_port": 5432,
        "username": "user",
        "password": "password",
        "root_database": "dev",
        "drivername": None,
    }

    username: Optional[str] = UNSET
    password: Optional[str] = field(default=UNSET, repr=False)
    root_database: Optional[str] = UNSET
    drivername: Optional[str] = UNSET

    def credentials(self, database: str, *, async_: bool = False) -> Credentials:
        """Produce the credentials for a database of this (resolved) config's server."""
        return Credentials(
            # For backwards compatibility, our hardcoded default is psycopg2, and async fixtures
            # will not work with psycopg2, so we instead swap the default to the preferred async
            # driver.
            drivername=detect_driver(self.drivername, async_=async_),
            host=self.host,
            port=self.port,
            database=database,
            username=self.username,
            password=self.password,
        )

    def environment(self):
        return {
            "POSTGRES_DB": self.root_database,
            "POSTGRES_USER": self.username,
            "POSTGRES_PASSWORD": self.password,
        }

    def check_fn(self):
        """Check that Postgres, rather than only the port Docker publishes, is accepting connections.

        Docker accepts connections on a published port before the server inside is listening.
        Postgres image also runs a temporary, non-listening server to initialize the database
        first, so a plain TCP connection is not evidence of postgres itself being up. So a
        `SSLRequest` is sent which Postgres answers with `S` or `N`.
        """
        import socket

        ssl_request = b"\x00\x00\x00\x08\x04\xd2\x16\x2f"

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        try:
            s.connect((self.host, int(self.port)))
            s.sendall(ssl_request)
            response = s.recv(1)
        except OSError:
            response = b""
        finally:
            s.close()

        if response not in (b"S", b"N"):
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed Postgres test container via given config: {self}"
            )


def detect_driver(drivername: Optional[str] = None, async_: bool = False) -> str:
    if drivername:
        return _async_variant(drivername) if async_ else drivername

    sqlalchemy = Distribution.from_name(name="sqlalchemy")
    if sqlalchemy.version >= "2.0" and any(Distribution.discover(name="psycopg")):
        return "postgresql+psycopg_async" if async_ else "postgresql+psycopg"

    if async_:
        if any(Distribution.discover(name="asyncpg")):
            return "postgresql+asyncpg"
    else:
        if any(Distribution.discover(name="psycopg2")) or any(
            Distribution.discover(name="psycopg2-binary")
        ):
            return "postgresql+psycopg2"

    raise ValueError(  # pragma: no cover
        "No suitable driver found for Postgres. Please install `psycopg`, `psycopg2`, "
        "`asyncpg`, or explicitly configure the `drivername=` field of `PostgresConfig`."
    )


def _async_variant(drivername: str) -> str:
    """Name the async dialect of a driver which has separate sync and async ones.

    `Credentials.create_engine` creates an async engine only for an async dialect, but psycopg 3
    (unlike asyncpg) is the same driver name for both, so `async_=True` has to select it.
    """
    if drivername == "postgresql+psycopg":
        return "postgresql+psycopg_async"
    return drivername
