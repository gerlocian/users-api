from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration, read from USERS_API_* environment variables."""

    model_config = SettingsConfigDict(env_prefix="USERS_API_")

    storage: Literal["memory", "postgres"] = "memory"


@lru_cache
def get_settings() -> Settings:
    """FastAPI dependency; tests override it with their own Settings."""
    return Settings()
