from typing import Any

import pymongo
import pytest

from pytest_mock_resources.companions import companion_value, with_companions
from pytest_mock_resources.fixture.mongo.config import MongoConfig, MongoCredentials


def mongo_fixture(scope="function"):
    @pytest.fixture(scope=scope)
    def credentials(*_, pmr_mongo_container):
        return _create_clean_database(pmr_mongo_container)

    @pytest.fixture(scope=scope)
    def client(*_, request, pmr_mongo_container):
        credentials = companion_value(
            request, "credentials", lambda: _create_clean_database(pmr_mongo_container)
        )

        limited_client = pymongo.MongoClient(**credentials.as_mongo_kwargs())
        limited_db = limited_client[credentials.database]

        limited_db.pmr_credentials = credentials
        return limited_db

    return with_companions(client, scope=scope, credentials=credentials)


def _create_clean_database(config: MongoConfig) -> MongoCredentials:
    assert config.root_database
    root_client: "pymongo.MongoClient[Any]" = pymongo.MongoClient(config.host, config.port)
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

    return config.credentials(db_id, username=db_id, password=password)
