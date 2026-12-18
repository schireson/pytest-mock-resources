from __future__ import annotations

from pytest_mock_resources.extras import require_extra
from pytest_mock_resources.fixture.base import Scope
from pytest_mock_resources.fixture.moto.action import MotoAction, S3Bucket, S3Object
from pytest_mock_resources.fixture.moto.container import (
    moto_config_fixture,
    pmr_moto_config,
    pmr_moto_container,
)
from pytest_mock_resources.fixture.moto.types import Credentials, Session

__all__ = [
    "Credentials",
    "MotoAction",
    "S3Bucket",
    "S3Object",
    "Session",
    "moto_fixture",
    "create_moto_fixture",
    "moto_config_fixture",
    "pmr_moto_config",
    "pmr_moto_container",
]


def moto_fixture(
    *ordered_actions: MotoAction,
    region_name: str = "us-east-1",
    scope: Scope = "function",
):
    """Produce a Moto fixture.

    Any number of fixture functions can be created. Under the hood they will all share the same
    moto server.

    .. note::

       Each test executes using a different (fake) AWS account through moto. If you create
       boto3 ``client``/``resource`` objects outside of the one handed to the test (for example,
       in the code under test), they should be sure to use the ``aws_access_key_id``,
       ``aws_secret_access_key``, ``aws_session_token``, and ``endpoint_url`` given by the
       ``<fixturename>.pmr_credentials`` attribute.

    .. note::

       A moto dashboard should be available for debugging while the container is running.
       By default it would be available at ``http://localhost:5555/moto-api/#`` (but
       the exact URL may be different depending on your host/port config.

    Args:
        ordered_actions: Any number of ordered actions to be run on test setup.
        region_name (str): The name of the AWS region to use, defaults to "us-east-1".
        scope (str): The scope of the fixture can be specified by the user, defaults to "function".
    """
    with require_extra(boto3="moto"):
        from pytest_mock_resources.fixture.moto.fixture import moto_fixture as impl

    return impl(*ordered_actions, region_name=region_name, scope=scope)


# Backwards compatible name.
create_moto_fixture = moto_fixture
