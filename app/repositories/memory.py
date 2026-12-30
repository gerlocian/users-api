import threading
from types import TracebackType
from typing import Self
from uuid import UUID

from app.domain.users import User
from app.repositories.users import InMemoryUserRepository, apply_user_changes


class InMemoryStorage:
    """The in-memory backend: plain dicts standing in for the databases (ADR 0002).

    Kept for CI and fast tests; do not delete as dead code."""

    def __init__(self) -> None:
        self.users: dict[UUID, User] = {}
        self.lock = threading.Lock()

    def unit_of_work(self) -> "InMemoryUnitOfWork":
        return InMemoryUnitOfWork(self)

    def close(self) -> None:
        pass


class InMemoryUnitOfWork:
    """Keeps its changes private until commit, then applies only those changes under the
    store's lock, so concurrent Units of Work never overwrite each other's writes."""

    def __init__(self, storage: InMemoryStorage) -> None:
        self._storage = storage

    def __enter__(self) -> Self:
        with self._storage.lock:
            self._users = InMemoryUserRepository(dict(self._storage.users))
        return self

    @property
    def users(self) -> InMemoryUserRepository:
        return self._users

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        pass  # Uncommitted changes live only in the private copy, which is dropped.

    def commit(self) -> None:
        with self._storage.lock:
            apply_user_changes(self._storage.users, self._users.changes)
            snapshot = dict(self._storage.users)
        self._users = InMemoryUserRepository(snapshot)
