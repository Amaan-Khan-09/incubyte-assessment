"""Create the administrator account."""

from sqlalchemy.orm import Session


class SeedError(Exception):
    """The admin account could not be created safely."""


def seed_admin(session: Session, email: str, password: str) -> bool:
    raise NotImplementedError


def main() -> None:
    raise NotImplementedError
