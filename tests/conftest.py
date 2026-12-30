from uuid import UUID, uuid4

import pytest
from alembic import command
from alembic.config import Config as AlembicConfig
from fastapi.testclient import TestClient
from sqlalchemy import make_url, text

import app.models.users  # noqa: F401  (registers the tables on Base.metadata)
from app.api.caller import get_caller
from app.clock import get_clock
from app.config import Config
from app.db import Base, make_engine
from app.domain.caller import Caller
from app.main import create_app
from tests.fakes import FakeClock

ADMINISTRATOR_ID = uuid4()


@pytest.fixture(scope="session")
def database_url():
    """The real-store run's database, or None for the in-memory run."""
    config = Config()
    if config.storage != "postgres":
        return None
    # The suite empties every table before each test: never point it at real data.
    database_name = make_url(config.database_url).database or ""
    if not database_name.endswith("_test"):
        pytest.exit(f"Refusing to run tests against {database_name!r}: use a *_test database.")
    return config.database_url


@pytest.fixture(scope="session", autouse=True)
def migrated_database(database_url):
    """Bring the test database to the latest migration once per run (testing the
    migrations as a side effect)."""
    if database_url is None:
        yield None
        return
    alembic_config = AlembicConfig("alembic.ini")
    alembic_config.set_main_option("sqlalchemy.url", database_url)
    command.upgrade(alembic_config, "head")
    engine = make_engine(database_url)
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def empty_database(migrated_database):
    """Every test starts from empty stores. Emptied before, so a failure leaves its data."""
    if migrated_database is None:
        return
    tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with migrated_database.begin() as connection:
        connection.execute(text(f"TRUNCATE {tables}"))


@pytest.fixture
def config():
    # Storage and database come from the environment, so USERS_API_STORAGE picks the
    # backend for the whole suite; the Administrator list is fixed for the tests.
    return Config(administrator_ids=[ADMINISTRATOR_ID])


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def app(config, clock):
    app = create_app(config)
    app.dependency_overrides[get_clock] = lambda: clock
    return app


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


@pytest.fixture
def act_as(app):
    """Stand in a caller until Sign In exists: act_as(user_id) makes every request theirs."""

    def _act_as(user_id: UUID) -> None:
        app.dependency_overrides[get_caller] = lambda: Caller(user_id=user_id)

    return _act_as


@pytest.fixture
def as_administrator(act_as):
    act_as(ADMINISTRATOR_ID)
