from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for ORM rows. Rows never leave the repositories layer."""


def make_engine(database_url: str) -> Engine:
    return create_engine(database_url, pool_pre_ping=True)
