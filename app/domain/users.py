from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
from uuid import UUID


class UserStatus(StrEnum):
    ACTIVE = "active"
    DEACTIVATED = "deactivated"


@dataclass(frozen=True)
class Demographics:
    """Facts about a User as a person, independent of any Application."""

    name: str
    email: str
    address: str | None = None
    date_of_birth: date | None = None


@dataclass(frozen=True)
class User:
    id: UUID
    demographics: Demographics
    status: UserStatus
    created_at: datetime


def normalize_email(email: str) -> str:
    """Emails are compared and stored without regard to letter case."""
    return email.strip().lower()
