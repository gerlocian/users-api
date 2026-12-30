from typing import Protocol

from app.config import Config
from app.repositories.memory import InMemoryStorage
from app.repositories.postgres import PostgresStorage
from app.services.unit_of_work import UnitOfWork


class Storage(Protocol):
    """One backend, chosen by USERS_API_STORAGE, that hands out Units of Work."""

    def unit_of_work(self) -> UnitOfWork: ...

    def close(self) -> None: ...


def build_storage(config: Config) -> Storage:
    if config.storage == "memory":
        return InMemoryStorage()
    assert config.database_url is not None  # Config refuses postgres without one.
    return PostgresStorage(config.database_url)
