"""Access tokens."""

from datetime import datetime, timedelta


class InvalidToken(Exception):
    """The token cannot be trusted."""


def create_access_token(user_id: int, secret: str, lifetime: timedelta, now: datetime | None = None) -> str:
    raise NotImplementedError


def read_access_token(token: str, secret: str) -> int:
    raise NotImplementedError
