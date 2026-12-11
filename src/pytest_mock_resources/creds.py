from dataclasses import dataclass, field
from typing import Any, Optional

from pytest_mock_resources.dictable import DictableCredentials
from pytest_mock_resources.extras import require_extra


@dataclass
class Credentials(DictableCredentials):
    """The credentials needed to connect to a specific database of a relational resource.

    These are typically obtained from the (resolved) config of the resource, for a specific
    database, or derived from an existing engine or session with :meth:`from_connection`.

    Examples:
        It's also directly dict-able.
        >>> creds = Credentials('d', 'l', 'p', 'baz', 'user', 'pass')
        >>> dict_creds = dict(creds)
    """

    drivername: str
    host: Optional[str]
    port: Optional[int]
    database: Optional[str]
    username: Optional[str]
    password: Optional[str] = field(repr=False)

    def as_url(self):
        """Return a stringified dbapi URL string."""
        with require_extra(sqlalchemy="sqlalchemy"):
            from pytest_mock_resources.sqlalchemy import compat

        return compat.render_url(self.as_sqlalchemy_url())

    def as_sqlalchemy_url(self):
        """Return a sqlalchemy :class:`sqlalchemy.engine.url.URL`."""
        with require_extra(sqlalchemy="sqlalchemy"):
            from pytest_mock_resources.sqlalchemy import compat

        return compat.URL(**self.as_sqlalchemy_url_kwargs())

    def create_engine(self, *, autocommit=False, **engine_kwargs):
        """Create the engine connected to this database.

        The engine is async if the driver is an async one (i.e. :code:`postgresql+asyncpg`).
        """
        with require_extra(sqlalchemy="sqlalchemy"):
            import sqlalchemy

        url = self.as_sqlalchemy_url()

        if autocommit:
            engine_kwargs["isolation_level"] = "AUTOCOMMIT"

        if getattr(url.get_dialect(), "is_async", None):
            from sqlalchemy.ext.asyncio import create_async_engine

            return create_async_engine(url, **engine_kwargs)

        return sqlalchemy.create_engine(url, **engine_kwargs)

    def as_sqlalchemy_url_kwargs(self):
        """Return the valid arguments to sqlalchemy :class:`sqlalchemy.engine.url.URL`."""
        return dict(self)

    def as_psycopg2_kwargs(self):
        """Return the valid arguments to sqlalchemy :class:`psycopg2.connect`."""
        return {
            "host": self.host,
            "port": self.port,
            "user": self.username,
            "password": self.password,
            "dbname": self.database,
        }

    @classmethod
    def from_connection(cls, connection: Any) -> "Credentials":
        """Derive the credentials of the database an engine or session is connected to.

        This accepts sqlalchemy engines and sessions, including their async equivalents.
        """
        url = _url_of(connection)
        return cls(
            drivername=url.drivername,
            host=url.host,
            port=url.port,
            database=url.database,
            username=url.username,
            password=url.password,
        )


def _url_of(connection: Any):
    # The checks are done by duck typing, so that no sqlalchemy imports are required.
    sync_session = getattr(connection, "sync_session", None)  # AsyncSession
    if sync_session is not None:
        connection = sync_session

    if hasattr(connection, "get_bind"):  # Session
        connection = connection.get_bind()

    sync_engine = getattr(connection, "sync_engine", None)  # AsyncEngine
    if sync_engine is not None:
        connection = sync_engine

    return getattr(connection, "engine", connection).url  # Connection or Engine
