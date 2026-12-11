"""Storage and lookup of users."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import ROLE_USER, User


class DuplicateEmail(Exception):
    """An account already uses this email address."""


class UserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, email: str, password_hash: str, role: str = ROLE_USER) -> User:
        """Insert a user. The caller commits.

        The unique constraint decides duplicates, so two simultaneous
        registrations cannot both succeed.
        """
        user = User(email=email, password_hash=password_hash, role=role)
        self._session.add(user)
        try:
            self._session.flush()
        except IntegrityError as error:
            self._session.rollback()
            if error.orig.diag.constraint_name == "uq_users_email":
                raise DuplicateEmail from error
            raise
        self._session.refresh(user)
        return user

    def get(self, user_id: int) -> User | None:
        return self._session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(User.email == email))
