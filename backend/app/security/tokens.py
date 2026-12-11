"""Signed, expiring access tokens (JWT, HS256).

A token carries only the user's id. Role and existence are read from the
database on each request, so they cannot go stale inside a token.
"""

from datetime import UTC, datetime, timedelta

import jwt

ALGORITHM = "HS256"


class InvalidToken(Exception):
    """The token is malformed, forged, expired or missing a claim."""


def create_access_token(user_id: int, secret: str, lifetime: timedelta, now: datetime | None = None) -> str:
    """Issue a token for `user_id` that expires `lifetime` after `now`."""
    issued_at = now or datetime.now(UTC)
    claims = {"sub": str(user_id), "iat": issued_at, "exp": issued_at + lifetime}
    return jwt.encode(claims, secret, algorithm=ALGORITHM)


def read_access_token(token: str, secret: str) -> int:
    """Return the user id from a valid token, or raise InvalidToken."""
    try:
        claims = jwt.decode(token, secret, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]})
        return int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError) as error:
        raise InvalidToken from error
