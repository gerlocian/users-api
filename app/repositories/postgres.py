from types import TracebackType
from typing import Self
from uuid import UUID

import psycopg
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db import make_engine
from app.domain.errors import EmailAlreadyInUse
from app.domain.users import Demographics, User, UserStatus
from app.models.users import USERS_EMAIL_KEY, UserRow


class PostgresStorage:
    """The real backend: Postgres for the Directory (ADR 0002)."""

    def __init__(self, database_url: str) -> None:
        self.engine = make_engine(database_url)
        self._sessions = sessionmaker(self.engine, expire_on_commit=False)

    def unit_of_work(self) -> "SqlAlchemyUnitOfWork":
        return SqlAlchemyUnitOfWork(self._sessions)

    def close(self) -> None:
        self.engine.dispose()


class SqlAlchemyUnitOfWork:
    """One database transaction: committed only by commit(), rolled back otherwise."""

    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self._sessions = sessions

    def __enter__(self) -> Self:
        self._session = self._sessions()
        self._users = PostgresUserRepository(self._session)
        return self

    @property
    def users(self) -> "PostgresUserRepository":
        return self._users

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._session.rollback()
        self._session.close()

    def commit(self) -> None:
        self._session.commit()


class PostgresUserRepository:
    """Converts between domain Users and UserRow; nothing outside sees a row."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> None:
        try:
            # A savepoint, flushed now: the unique constraint is checked here, and a
            # refusal undoes only this insert, leaving the transaction to the Unit of Work.
            with self._session.begin_nested():
                self._session.add(_to_row(user))
        except IntegrityError as error:
            if _violated_constraint(error) == USERS_EMAIL_KEY:
                raise EmailAlreadyInUse() from error
            raise

    def get(self, user_id: UUID) -> User | None:
        row = self._session.get(UserRow, user_id)
        return _to_domain(row) if row else None

    def get_by_email(self, email: str) -> User | None:
        row = self._session.scalars(select(UserRow).where(UserRow.email == email)).one_or_none()
        return _to_domain(row) if row else None


def _violated_constraint(error: IntegrityError) -> str | None:
    """The name of the constraint Postgres refused the write under, if it says."""
    if isinstance(error.orig, psycopg.Error) and error.orig.diag is not None:
        return error.orig.diag.constraint_name
    return None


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
