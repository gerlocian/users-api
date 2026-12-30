import pytest
from fastapi.testclient import TestClient

from app.clock import get_clock
from app.config import Config, get_config
from app.main import create_app
from tests.fakes import FakeClock


@pytest.fixture
def config():
    # Read from the environment so USERS_API_STORAGE picks the backend for the whole suite.
    return Config()


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def app(config, clock):
    app = create_app()
    app.dependency_overrides[get_config] = lambda: config
    app.dependency_overrides[get_clock] = lambda: clock
    return app


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client
