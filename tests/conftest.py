import pytest
from fastapi.testclient import TestClient

from app.clock import get_clock
from app.config import Settings, get_settings
from app.main import create_app
from tests.fakes import FakeClock


@pytest.fixture
def settings():
    # Read from the environment so USERS_API_STORAGE picks the backend for the whole suite.
    return Settings()


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def app(settings, clock):
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_clock] = lambda: clock
    return app


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client
