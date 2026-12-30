from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """All service configuration, read from USERS_API_* environment variables.

    Named Config, not Settings: a Setting is a User preference in the domain (GLOSSARY.md).
    """

    model_config = SettingsConfigDict(env_prefix="USERS_API_")

    storage: Literal["memory", "postgres"] = "memory"


@lru_cache
def get_config() -> Config:
    """FastAPI dependency; tests override it with their own Config."""
    return Config()
