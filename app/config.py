from typing import Literal
from uuid import UUID

from fastapi import Request
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """All service configuration, read from USERS_API_* environment variables.

    Named Config, not Settings: a Setting is a User preference in the domain (GLOSSARY.md).
    """

    model_config = SettingsConfigDict(env_prefix="USERS_API_")

    storage: Literal["memory", "postgres"] = "memory"
    # SQLAlchemy URL, e.g. postgresql+psycopg://user:password@host:5432/dbname
    database_url: str | None = None

    # Until Roles exist (slice 9), the Users treated as Administrators. JSON list of ids.
    administrator_ids: list[UUID] = []

    @model_validator(mode="after")
    def _require_database_url_for_postgres(self) -> "Config":
        # Refuse to start half-configured rather than fail on the first request.
        if self.storage == "postgres" and not self.database_url:
            raise ValueError("USERS_API_DATABASE_URL is required when USERS_API_STORAGE=postgres")
        return self


def get_config(request: Request) -> Config:
    """FastAPI dependency: the Config the app was created with."""
    config: Config = request.app.state.config
    return config
