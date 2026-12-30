from types import TracebackType
from typing import Self

from sqlalchemy.orm import Session, sessionmaker

from app.db import make_engine
from app.repositories.users import PostgresUserRepository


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
    def users(self) -> PostgresUserRepository:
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
