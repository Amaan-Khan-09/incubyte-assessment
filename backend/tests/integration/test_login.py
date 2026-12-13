import jwt
import pytest

from app.security.tokens import read_access_token
from tests.integration.api_helpers import JWT_SECRET, PASSWORD

LOGIN = "/api/auth/login"


@pytest.fixture
def account(client) -> dict:
    return client.post(
        "/api/auth/register", json={"email": "asha@example.com", "password": PASSWORD}
    ).json()


def login(client, email="asha@example.com", password=PASSWORD):
    return client.post(LOGIN, json={"email": email, "password": password})


def test_returns_a_bearer_token_and_the_user(client, account):
    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"] == account
    assert read_access_token(body["access_token"], JWT_SECRET) == account["id"]


def test_the_token_lasts_60_minutes(client, account):
    token = login(client).json()["access_token"]

    claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])

    assert claims["exp"] - claims["iat"] == 60 * 60


def test_email_is_matched_ignoring_case_and_spaces(client, account):
    assert login(client, email=" ASHA@Example.com ").status_code == 200


@pytest.mark.parametrize(
    ("credentials", "message"),
    [
        ({"password": "wrong password"}, "Incorrect password."),
        ({"email": "nobody@example.com"}, "No account linked to this email."),
    ],
    ids=["wrong-password", "unknown-email"],
)
def test_a_failed_login_says_which_part_was_wrong(client, account, credentials, message):
    response = login(client, **credentials)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": message}


@pytest.mark.parametrize(
    "body",
    [{"email": "asha@example.com"}, {"password": PASSWORD}, {"email": "a@example.com", "password": "x" * 129}],
    ids=["no-password", "no-email", "oversized-password"],
)
def test_rejects_incomplete_or_oversized_requests(client, body):
    assert client.post(LOGIN, json=body).status_code == 422
