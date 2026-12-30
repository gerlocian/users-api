"""The Users Repository interface and its in-memory implementation.

No database imports here: services import this module (spec #3, ADR 0002).
"""

from typing import Protocol
from uuid import UUID

from app.domain.errors import EmailAlreadyInUse
from app.domain.users import User


class UserRepository(Protocol):
    def add(self, user: User) -> None:
        """Raises EmailAlreadyInUse if another User has the same (normalized) email."""
        ...

    def get(self, user_id: UUID) -> User | None: ...

    def get_by_email(self, email: str) -> User | None:
        """`email` must already be normalized."""
        ...


class InMemoryUserRepository:
    """Reads a snapshot of the store and keeps its own changes apart until the Unit of
    Work commits them."""

    def __init__(self, snapshot: dict[UUID, User]) -> None:
        self._snapshot = snapshot
        self.changes: dict[UUID, User] = {}

    def add(self, user: User) -> None:
        if self.get_by_email(user.demographics.email) is not None:
            raise EmailAlreadyInUse()
        self.changes[user.id] = user

    def get(self, user_id: UUID) -> User | None:
        return self.changes.get(user_id) or self._snapshot.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        return _find_by_email({**self._snapshot, **self.changes}, email)


def apply_user_changes(rows: dict[UUID, User], changes: dict[UUID, User]) -> None:
    """Apply committed changes to the store, enforcing unique emails the way the
    database's unique constraint does. Call with the store's lock held."""
    for user in changes.values():
        other = _find_by_email(rows, user.demographics.email)
        if other is not None and other.id != user.id:
            raise EmailAlreadyInUse()
    rows.update(changes)


def _find_by_email(rows: dict[UUID, User], email: str) -> User | None:
    return next((u for u in rows.values() if u.demographics.email == email), None)
