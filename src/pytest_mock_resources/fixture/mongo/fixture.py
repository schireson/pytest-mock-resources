from dataclasses import dataclass
from typing import Optional

import pymongo
import pytest

from pytest_mock_resources.dictable import DictableCredentials
from pytest_mock_resources.urls import render_url


@dataclass
class MongoCredentials(DictableCredentials):
    """Return as `pmr_credentials` attribute on the mongo fixture."""

    host: str
    port: int
    database: str
    username: Optional[str]
    password: Optional[str]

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


def mongo_fixture(scope="function"):
    @pytest.fixture(scope=scope)
    def _(pmr_mongo_container, pmr_mongo_config):
        return _create_clean_database(pmr_mongo_config)

    return _


def _create_clean_database(config):
    root_client = pymongo.MongoClient(config.host, config.port)
    root_db = root_client[config.root_database]

    # Create a collection called `pytestMockResourceDbs' in the admin tab if not already created.
    db_collection = root_db["pytestMockResourcesDbs"]

    # Create a Document in the `pytestMockResourcesDbs` collection.
    result = db_collection.insert_one({})

    #  Create a database where the name is equal to that ID.
    db_id = str(result.inserted_id)
    new_database = root_client[db_id]

    #  Create a user as that databases owner
    password = "password"  # noqa: S105
    new_database.command("createUser", db_id, pwd=password, roles=["dbOwner"])

    #  pass back an authenticated db connection
    limited_client = pymongo.MongoClient(
        config.host, config.port, username=db_id, password=password, authSource=db_id
    )
    limited_db = limited_client[db_id]

    limited_db.pmr_credentials = MongoCredentials(
        host=config.host,
        port=config.port,
        username=db_id,
        password=password,
        database=db_id,
    )
    return limited_db
