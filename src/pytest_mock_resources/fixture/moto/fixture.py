from __future__ import annotations

import boto3
import pytest

from pytest_mock_resources.action import validate_actions
from pytest_mock_resources.fixture.base import Scope
from pytest_mock_resources.fixture.moto.action import apply_ordered_actions, MotoAction
from pytest_mock_resources.fixture.moto.config import endpoint_url
from pytest_mock_resources.fixture.moto.types import Credentials, Session


def moto_fixture(
    *ordered_actions: MotoAction,
    region_name: str = "us-east-1",
    scope: Scope = "function",
):
    validate_actions(ordered_actions, fixture="moto")

    @pytest.fixture(scope=scope)
    def _fixture(pmr_moto_container, pmr_moto_config) -> Session:
        url = endpoint_url(pmr_moto_config)
        credentials = Credentials.from_endpoint_url(url, region_name=region_name)

        session = Session(
            boto3.Session(
                aws_access_key_id=credentials.aws_access_key_id,
                aws_secret_access_key=credentials.aws_secret_access_key,
                aws_session_token=credentials.aws_session_token,
                region_name=region_name,
            ),
            endpoint_url=credentials.endpoint_url,
            pmr_credentials=credentials,
        )
        apply_ordered_actions(session, ordered_actions)
        return session

    return _fixture
