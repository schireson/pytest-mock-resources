from importlib import import_module

import pytest

import pytest_mock_resources
from pytest_mock_resources import fixture as fixture_package

RESOURCES = ["mongo", "moto", "mssql", "mysql", "postgres", "redis", "redshift", "sqlite"]


@pytest.mark.parametrize("resource", RESOURCES)
def test_create_names_are_aliases_of_the_fixture_names(resource):
    new, old = f"{resource}_fixture", f"create_{resource}_fixture"

    resource_package = import_module(f"pytest_mock_resources.fixture.{resource}")

    for module in (pytest_mock_resources, fixture_package, resource_package):
        assert getattr(module, old) is getattr(module, new)
        assert new in module.__all__
        assert old in module.__all__


def test_create_postgres_container_fixture_is_an_alias():
    assert (
        pytest_mock_resources.create_postgres_container_fixture
        is pytest_mock_resources.postgres_container_fixture
    )
