from typing import Protocol
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.errors import EmailAlreadyInUse
from app.domain.users import Demographics, User, UserStatus
from app.models.users import UserRow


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


class PostgresUserRepository:
    """Converts between domain Users and UserRow; nothing outside sees a row."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> None:
        self._session.add(_to_row(user))
        try:
            # Flush now so the unique constraint is checked here, not at commit.
            self._session.flush()
        except IntegrityError as error:
            self._session.rollback()
            if "users_email_key" in str(error.orig):
                raise EmailAlreadyInUse() from error
            raise

    def get(self, user_id: UUID) -> User | None:
        row = self._session.get(UserRow, user_id)
        return _to_domain(row) if row else None

    def get_by_email(self, email: str) -> User | None:
        row = self._session.scalars(select(UserRow).where(UserRow.email == email)).one_or_none()
        return _to_domain(row) if row else None


def _to_row(user: User) -> UserRow:
    return UserRow(
        id=user.id,
        name=user.demographics.name,
        email=user.demographics.email,
        address=user.demographics.address,
        date_of_birth=user.demographics.date_of_birth,
        status=user.status.value,
        created_at=user.created_at,
    )


def _to_domain(row: UserRow) -> User:
    return User(
        id=row.id,
        demographics=Demographics(
            name=row.name,
            email=row.email,
            address=row.address,
            date_of_birth=row.date_of_birth,
        ),
        status=UserStatus(row.status),
        created_at=row.created_at,
    )
