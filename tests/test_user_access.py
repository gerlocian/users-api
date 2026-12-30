"""Abuse cases: only Administrators may create or read Users."""

from uuid import uuid4

import pytest

from tests.conftest import ADMINISTRATOR_ID

ADA = {"name": "Ada Lovelace", "email": "ada@example.com"}
SOME_USER = "/v1/users/00000000-0000-4000-8000-000000000000"


def administrator_requests(client):
    return [client.post("/v1/users", json=ADA), client.get(SOME_USER)]


def test_without_a_stand_in_every_caller_is_refused_until_sign_in_exists(client):
    for response in administrator_requests(client):
        assert response.status_code == 401
        assert response.json()["code"] == "not_authenticated"
        assert response.headers["www-authenticate"] == "Bearer"


def test_a_user_who_is_not_an_administrator_is_refused(client, act_as):
    act_as(uuid4())

    for response in administrator_requests(client):
        assert response.status_code == 403
        assert response.json()["code"] == "not_allowed"


@pytest.mark.usefixtures("as_administrator")
def test_a_refused_caller_cannot_tell_whether_a_user_exists(client, act_as):
    user_id = client.post("/v1/users", json=ADA).json()["id"]
    act_as(uuid4())

    existing = client.get(f"/v1/users/{user_id}")
    missing = client.get(SOME_USER)

    assert existing.status_code == missing.status_code == 403
    assert existing.json() == missing.json()


def test_a_user_on_the_administrator_list_is_allowed(client, act_as):
    act_as(ADMINISTRATOR_ID)

    assert client.post("/v1/users", json=ADA).status_code == 201
