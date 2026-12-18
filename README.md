[![Test](https://github.com/schireson/pytest-mock-resources/actions/workflows/test.yml/badge.svg)](https://github.com/schireson/pytest-mock-resources/actions/workflows/test.yml)
[![codecov](https://codecov.io/gh/schireson/pytest-mock-resources/branch/main/graph/badge.svg)](https://codecov.io/gh/schireson/pytest-mock-resources)
[![Documentation Status](https://readthedocs.org/projects/pytest-mock-resources/badge/?version=latest)](https://pytest-mock-resources.readthedocs.io/en/latest/?badge=latest)

## Introduction

Code which depends on external resources such a databases (postgres, redshift, etc) can be difficult
to write automated tests for. Conventional wisdom might be to mock or stub out the actual database
calls and assert that the code works correctly before/after the calls.

However take the following, _simple_ example:

```python
def serialize(users):
    return [
        {
            'user': user.serialize(),
            'address': user.address.serialize(),
            'purchases': [p.serialize() for p in user.purchases],
        }
        for user in users
    ]

def view_function(session):
    users = session.query(User).join(Address).options(selectinload(User.purchases)).all()
    return serialize(users)
```

Sure, you can test `serialize`, but whether the actual **query** did the correct thing _truly_
requires that you execute the query.

## The Pitch

Having tests depend upon a **real** postgres instance running somewhere is a pain, very fragile, and
prone to issues across machines and test failures.

Therefore `pytest-mock-resources` (primarily) works by managing the lifecycle of docker containers
and providing access to them inside your tests.

As such, this package makes 2 primary assumptions:

- You're using `pytest` (hopefully that's appropriate, given the package name)
- For many resources, `docker` is required to be available and running (or accessible through remote
  docker).

If you aren't familiar with Pytest Fixtures, you can read up on them in the [Pytest
documentation](https://docs.pytest.org/en/latest/fixture.html).

In the above example, your test file could look something like

```python
from pytest_mock_resources import postgres_fixture
from models import ModelBase

pg = postgres_fixture(ModelBase, session=True)

def test_view_function_empty_db(pg):
  response = view_function(pg)
  assert response == ...

def test_view_function_user_without_purchases(pg):
  pg.add(User(...))
  pg.flush()

  response = view_function(pg)
  assert response == ...

def test_view_function_user_with_purchases(pg):
  pg.add(User(..., purchases=[Purchase(...)]))
  pg.flush()

  response = view_function(pg)
  assert response == ...
```

## Existing Resources (many more possible)

- SQLite

  ```python
  from pytest_mock_resources import sqlite_fixture
  ```

- Postgres

  ```python
  from pytest_mock_resources import postgres_fixture
  ```

- Redshift

  **note** Uses postgres under the hood, but the fixture tries to support as much redshift
  functionality as possible (including redshift's `COPY`/`UNLOAD` commands).

  ```python
  from pytest_mock_resources import redshift_fixture
  ```

- Mongo

  ```python
  from pytest_mock_resources import mongo_fixture
  ```

- Redis

  ```python
  from pytest_mock_resources import redis_fixture
  ```

- MySQL

  ```python
  from pytest_mock_resources import mysql_fixture
  ```

- SQL Server

  ```python
  from pytest_mock_resources import mssql_fixture
  ```

- Moto

  ```python
  from pytest_mock_resources import moto_fixture
  ```

## Features

General features include:

- Support for "actions" which pre-populate the resource you're mocking before the test
- [Async fixtures](https://pytest-mock-resources.readthedocs.io/en/stable/async.html)
- Custom [configuration](https://pytest-mock-resources.readthedocs.io/en/stable/config.html) for container/resource startup

## Installation

```bash
pip install "pytest-mock-resources[postgres-binary]"  # plus the extra(s) for the resources you use
```

See the [installation docs](https://pytest-mock-resources.readthedocs.io/en/stable/) for every extra, and for
Docker requirements.

## Documentation

Full documentation, including a page for each resource, is at
[pytest-mock-resources.readthedocs.io](https://pytest-mock-resources.readthedocs.io/en/stable/).

Feel free to file an [issue](https://github.com/schireson/pytest-mock-resources/issues) if you find
any bugs or want to start a conversation around a mock resource you want implemented!
