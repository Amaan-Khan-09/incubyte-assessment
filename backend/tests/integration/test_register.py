from concurrent.futures import ThreadPoolExecutor

import pytest

from app.repositories.users import UserRepository
from app.security.passwords import verify_password
from tests.integration.api_helpers import PASSWORD

REGISTER = "/api/auth/register"


def register(client, email="asha@example.com", password=PASSWORD, **extra):
    return client.post(REGISTER, json={"email": email, "password": password, **extra})


def test_creates_an_account_without_exposing_the_password(client):
    response = register(client)

    assert response.status_code == 201
    assert response.json() == {"id": 1, "email": "asha@example.com", "role": "user"}


def test_stores_only_a_password_hash(client, db_session):
    register(client)

    stored = UserRepository(db_session).get_by_email("asha@example.com")
    assert stored.password_hash != PASSWORD
    assert verify_password(PASSWORD, stored.password_hash)


def test_trims_and_lowercases_the_email(client):
    response = register(client, email="  Asha@Example.COM ")

    assert response.json()["email"] == "asha@example.com"


def test_rejects_a_second_account_for_the_same_email_in_any_case(client):
    register(client)

    response = register(client, email="ASHA@example.com")

    assert response.status_code == 409
    assert response.json() == {"detail": "An account with this email already exists."}


def test_nobody_can_register_themselves_as_admin(client):
    response = register(client, role="admin")

    assert response.status_code == 201
    assert response.json()["role"] == "user"


@pytest.mark.parametrize(
    "body",
    [
        {"email": "not-an-email", "password": PASSWORD},
        {"email": "asha@example.com", "password": "short12"},
        {"email": "asha@example.com", "password": "x" * 129},
        {"email": "asha@example.com"},
        {"password": PASSWORD},
    ],
    ids=["bad-email", "7-char-password", "oversized-password", "no-password", "no-email"],
)
def test_rejects_invalid_input_and_stores_nothing(client, db_session, body):
    response = client.post(REGISTER, json=body)

    assert response.status_code == 422
    assert UserRepository(db_session).get(1) is None


def test_accepts_a_password_of_exactly_8_characters(client):
    assert register(client, password="12345678").status_code == 201


def test_validation_errors_do_not_echo_the_password(client):
    response = register(client, password="hunter2")

    assert response.status_code == 422
    assert "hunter2" not in response.text


def test_simultaneous_registrations_create_exactly_one_account(client):
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(lambda _: register(client).status_code, range(8)))

    assert sorted(statuses) == [201] + [409] * 7
