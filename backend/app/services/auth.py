"""Account rules."""

from sqlalchemy.orm import Session

from app.models import ROLE_USER, User
from app.repositories.users import UserRepository
from app.security.passwords import hash_password, verify_password

# Checked when no account exists, so both kinds of failed login take as long.
_UNUSED_HASH = hash_password("no account has this password")


class InvalidCredentials(Exception):
    """The email and password do not match an account."""


def normalise_email(email: str) -> str:
    """Make addresses that differ only in case or spacing the same account."""
    return email.strip().lower()


class AuthService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._users = UserRepository(session)

    def register(self, email: str, password: str, role: str = ROLE_USER) -> User:
        """Create an account, or raise DuplicateEmail."""
        user = self._users.add(normalise_email(email), hash_password(password), role)
        self._session.commit()
        return user

    def authenticate(self, email: str, password: str) -> User:
        """Return the matching user, or raise InvalidCredentials."""
        user = self._users.get_by_email(normalise_email(email))
        password_matches = verify_password(password, user.password_hash if user else _UNUSED_HASH)
        if user is None or not password_matches:
            raise InvalidCredentials
        return user
