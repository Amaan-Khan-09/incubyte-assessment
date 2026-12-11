from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.security.tokens import InvalidToken, create_access_token, read_access_token

SECRET = "unit-test-secret-that-is-32-chars!"
ONE_HOUR = timedelta(minutes=60)


def test_token_round_trips_the_user_id():
    token = create_access_token(42, SECRET, ONE_HOUR)

    assert read_access_token(token, SECRET) == 42


def test_token_expires_after_its_lifetime():
    issued = datetime.now(UTC) - ONE_HOUR - timedelta(seconds=1)
    token = create_access_token(42, SECRET, ONE_HOUR, now=issued)

    with pytest.raises(InvalidToken):
        read_access_token(token, SECRET)


def test_rejects_a_token_signed_with_another_secret():
    token = create_access_token(42, "another-secret-that-is-32-chars!!", ONE_HOUR)

    with pytest.raises(InvalidToken):
        read_access_token(token, SECRET)


@pytest.mark.parametrize("token", ["", "not-a-token", "a.b.c"])
def test_rejects_malformed_tokens(token):
    with pytest.raises(InvalidToken):
        read_access_token(token, SECRET)


def test_rejects_an_unsigned_token():
    claims = {"sub": "42", "exp": datetime.now(UTC) + ONE_HOUR}
    token = jwt.encode(claims, key=None, algorithm="none")

    with pytest.raises(InvalidToken):
        read_access_token(token, SECRET)


@pytest.mark.parametrize(
    "claims",
    [
        {"sub": "42"},
        {"exp": datetime.now(UTC) + ONE_HOUR},
        {"sub": "not-a-number", "exp": datetime.now(UTC) + ONE_HOUR},
    ],
    ids=["no-expiry", "no-subject", "non-numeric-subject"],
)
def test_rejects_signed_tokens_with_unusable_claims(claims):
    token = jwt.encode(claims, SECRET, algorithm="HS256")

    with pytest.raises(InvalidToken):
        read_access_token(token, SECRET)
