from datetime import datetime, timezone

import pytest
from sqlalchemy import DateTime, ForeignKey, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from pytest_mock_resources import Rows, sqlite_fixture


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"
    __table_args__ = {"schema": "private"}  # Schemas work, as they would in postgres.

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Member(Base):
    __tablename__ = "member"
    __table_args__ = {"schema": "private"}

    id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("private.team.id"))


created_at = datetime(2020, 1, 1, tzinfo=timezone.utc)

# Swapping `sqlite_fixture` for `postgres_fixture` is the only change needed to run the same
# tests against a real postgres database.
db = sqlite_fixture(Base, Rows(Team(id=1, created_at=created_at)), session=True)


def test_timezone_aware_datetimes(db):
    assert db.scalar(select(Team.created_at)) == created_at


def test_foreign_keys_are_enforced(db):
    db.add(Member(id=1, team_id=999))

    with pytest.raises(IntegrityError):
        db.flush()
