from datetime import timedelta

import pytest

pytestmark = pytest.mark.usefixtures("as_administrator")

ADA = {
    "name": "Ada Lovelace",
    "email": "ada@example.com",
    "address": "12 St James's Square, London",
    "date_of_birth": "1815-12-10",
}


def test_administrator_creates_a_user_and_reads_them_back(client):
    created = client.post("/v1/users", json=ADA)

    assert created.status_code == 201
    user = created.json()
    assert user["name"] == "Ada Lovelace"
    assert user["email"] == "ada@example.com"
    assert user["address"] == "12 St James's Square, London"
    assert user["date_of_birth"] == "1815-12-10"
    assert user["status"] == "active"
    assert created.headers["location"] == f"/v1/users/{user['id']}"

    read = client.get(f"/v1/users/{user['id']}")

    assert read.status_code == 200
    assert read.json() == user


def test_reading_an_unknown_user_answers_not_found(client):
    response = client.get("/v1/users/00000000-0000-4000-8000-000000000000")

    assert response.status_code == 404
    assert response.json()["code"] == "user_not_found"


def test_email_is_stored_in_lower_case(client):
    user = client.post("/v1/users", json={**ADA, "email": "Ada@Example.COM"}).json()

    assert user["email"] == "ada@example.com"
    assert client.get(f"/v1/users/{user['id']}").json()["email"] == "ada@example.com"


def test_an_email_differing_only_by_letter_case_is_refused(client):
    client.post("/v1/users", json=ADA)

    impostor = {**ADA, "name": "Impostor", "email": "ADA@example.com"}

    response = client.post("/v1/users", json=impostor)

    assert response.status_code == 409
    assert response.json()["code"] == "email_already_in_use"


def test_an_invalid_email_is_refused(client):
    response = client.post("/v1/users", json={**ADA, "email": "not-an-email"})

    assert response.status_code == 422
    assert response.json()["code"] == "invalid_request"
    assert response.json()["errors"][0]["field"] == "email"


def test_a_malformed_user_id_is_refused(client):
    response = client.get("/v1/users/not-a-uuid")

    assert response.status_code == 422
    assert response.json()["code"] == "invalid_request"


def test_a_user_records_when_they_were_created(client, clock):
    clock.advance(timedelta(days=3))

    user = client.post("/v1/users", json=ADA).json()

    assert user["created_at"] == "2026-01-04T09:00:00Z"
