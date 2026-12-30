from types import TracebackType
from typing import Protocol, Self

from app.repositories.users import UserRepository


class UnitOfWork(Protocol):
    """The only way services read and commit. Use as a context manager: anything not
    committed when the block ends is rolled back."""

    @property
    def users(self) -> UserRepository: ...

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...

    def commit(self) -> None: ...
