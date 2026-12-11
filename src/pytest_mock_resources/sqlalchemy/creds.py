from dataclasses import dataclass
from typing import Optional

from sqlalchemy.orm import Session

from pytest_mock_resources.dictable import DictableCredentials
from pytest_mock_resources.sqlalchemy import compat


@dataclass
class Credentials(DictableCredentials):
    """Return as `pmr_credentials` attribute on supported sqlalchemy-based fixtures.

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
    password: Optional[str]

    def as_url(self):
        """Return a stringified dbapi URL string."""
        return compat.render_url(self.as_sqlalchemy_url())

    def as_sqlalchemy_url(self):
        """Return a sqlalchemy :class:`sqlalchemy.engine.url.URL`."""
        return compat.URL(**self.as_sqlalchemy_url_kwargs())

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
    def assign_from_connection(cls, connection):
        if isinstance(connection, Session):
            url = connection.connection().engine.url
        else:
            url = connection.url

        instance = cls(
            drivername=url.drivername,
            host=url.host,
            port=url.port,
            username=url.username,
            password=url.password,
            database=url.database,
        )
        connection.pmr_credentials = instance
        return instance

    @classmethod
    def assign_from_credentials(cls, engine, **credentials):
        instance = cls(**credentials)
        engine.pmr_credentials = instance
        return instance
