import pytest
from pydantic import ValidationError

from app.main import create_app


def test_the_service_refuses_to_start_on_postgres_without_a_database_url(monkeypatch):
    monkeypatch.setenv("USERS_API_STORAGE", "postgres")
    monkeypatch.delenv("USERS_API_DATABASE_URL", raising=False)

    with pytest.raises(ValidationError, match="USERS_API_DATABASE_URL is required"):
        create_app()
