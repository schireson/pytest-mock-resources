from __future__ import annotations

import secrets
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pytest_mock_resources.extras import require_extra

if TYPE_CHECKING:
    from boto3 import Session as Boto3Session
else:
    # Avoid NameError. This is being defensive because the annotation shouldn't actually be evaluated.
    Boto3Session = object


def generate_account_id() -> str:
    """Generate a random 12-digit account id, which moto uses to isolate state between accounts.

    The id must be unique across fixtures created concurrently (in different processes, or in the
    same instant), so it cannot be derived from the time.
    """
    return str(secrets.randbelow(10**12)).zfill(12)


@dataclass
class Credentials:
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_session_token: str
    endpoint_url: str
    region_name: str = "us-east-1"

    @classmethod
    def from_endpoint_url(
        cls, url: str, account_id: str | None = None, region_name: str = "us-east-1"
    ):
        if account_id is None:
            account_id = generate_account_id()

        with require_extra(boto3="moto"):
            import boto3

        sts = boto3.client(
            "sts",
            endpoint_url=url,
            aws_access_key_id="test",
            aws_secret_access_key="test",  # noqa: S106
            region_name=region_name,
        )
        response = sts.assume_role(
            RoleArn=f"arn:aws:iam::{account_id}:role/my-role",
            RoleSessionName="test-session-name",
            ExternalId="test-external-id",
        )

        return cls(
            aws_access_key_id=response["Credentials"]["AccessKeyId"],
            aws_secret_access_key=response["Credentials"]["SecretAccessKey"],
            aws_session_token=response["Credentials"]["SessionToken"],
            endpoint_url=url,
            region_name=region_name,
        )

    def as_kwargs(self):
        return {
            "aws_access_key_id": self.aws_access_key_id,
            "aws_secret_access_key": self.aws_secret_access_key,
            "aws_session_token": self.aws_session_token,
            "endpoint_url": self.endpoint_url,
            "region_name": self.region_name,
        }


@dataclass
class Session:
    """Wrap the vanilla boto3 Session object, automatically inserting the endpoint_url field."""

    session: Boto3Session
    endpoint_url: str
    pmr_credentials: Credentials

    def client(self, service_name, **kwargs):
        return self.session.client(service_name, endpoint_url=self.endpoint_url, **kwargs)

    def resource(self, service_name, **kwargs):
        return self.session.resource(service_name, endpoint_url=self.endpoint_url, **kwargs)
