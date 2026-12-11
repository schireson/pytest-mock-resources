"""Verify that optional dependencies are only required by the fixtures which actually use them.

Runs in a subprocess where importing the given modules fails, as if they were not installed.
"""
import subprocess
import sys
import textwrap

import pytest

BLOCK_MODULES = textwrap.dedent(
    """
    import sys

    BLOCKED = {blocked!r}


    class BlockModules:
        def find_spec(self, name, path=None, target=None):
            if name.split(".")[0] in BLOCKED:
                raise ModuleNotFoundError(f"No module named {{name!r}}", name=name.split(".")[0])


    sys.meta_path.insert(0, BlockModules())
    """
)


def run_without(*modules: str, code: str):
    script = BLOCK_MODULES.format(blocked=set(modules)) + textwrap.dedent(code)
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_import_and_non_sqlalchemy_resources():
    run_without(
        "sqlalchemy",
        code="""
        import pytest_mock_resources
        from pytest_mock_resources import (
            mongo_fixture,
            moto_fixture,
            postgres_config_fixture,
            postgres_container_fixture,
            redis_fixture,
            MongoConfig,
            PostgresConfig,
            pmr_postgres_container,
            RedisConfig,
            S3Bucket,
        )

        mongo_fixture()
        redis_fixture()
        moto_fixture()
        postgres_config_fixture(version="16")
        postgres_container_fixture()
        assert PostgresConfig(port=1234).resolve().port == 1234

        assert "sqlalchemy" not in sys.modules
        """,
    )


def test_credentials_without_sqlalchemy():
    run_without(
        "sqlalchemy",
        code="""
        from pytest_mock_resources import Credentials, PostgresConfig

        config = PostgresConfig(drivername="postgresql+psycopg2").resolve()
        credentials = config.credentials("some_database")
        assert isinstance(credentials, Credentials)
        assert credentials.as_psycopg2_kwargs()["dbname"] == "some_database"
        assert "password" not in repr(credentials)

        for method in (credentials.as_url, credentials.create_engine):
            try:
                method()
            except ImportError as e:
                assert "pytest-mock-resources[sqlalchemy]" in str(e), str(e)
            else:
                raise AssertionError("Expected an ImportError")

        assert "sqlalchemy" not in sys.modules
        """,
    )


@pytest.mark.parametrize(
    "factory",
    [
        "postgres_fixture",
        "redshift_fixture",
        "mssql_fixture",
        "mysql_fixture",
        "sqlite_fixture",
    ],
)
def test_sqlalchemy_fixtures_explain_the_missing_extra(factory):
    run_without(
        "sqlalchemy",
        code=f"""
        import pytest_mock_resources

        try:
            pytest_mock_resources.{factory}()
        except ImportError as e:
            assert "pytest-mock-resources[sqlalchemy]" in str(e), str(e)
        else:
            raise AssertionError("Expected an ImportError")
        """,
    )


@pytest.mark.parametrize("name", ["Rows", "Statements", "StaticStatements"])
def test_sqlalchemy_exports_explain_the_missing_extra(name):
    run_without(
        "sqlalchemy",
        code=f"""
        import pytest_mock_resources

        try:
            pytest_mock_resources.{name}
        except ImportError as e:
            assert "pytest-mock-resources[sqlalchemy]" in str(e), str(e)
        else:
            raise AssertionError("Expected an ImportError")
        """,
    )


@pytest.mark.parametrize(
    "module,extra,factory",
    [
        ("pymongo", "mongo", "mongo_fixture"),
        ("redis", "redis", "redis_fixture"),
        ("boto3", "moto", "moto_fixture"),
    ],
)
def test_other_optional_dependencies_explain_the_missing_extra(module, extra, factory):
    run_without(
        module,
        code=f"""
        import pytest_mock_resources

        try:
            pytest_mock_resources.{factory}()
        except ImportError as e:
            assert "pytest-mock-resources[{extra}]" in str(e), str(e)
        else:
            raise AssertionError("Expected an ImportError")
        """,
    )
