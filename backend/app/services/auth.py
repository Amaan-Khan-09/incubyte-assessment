"""Account rules."""

from sqlalchemy.orm import Session

from app.models import ROLE_USER, User
from app.repositories.users import UserRepository
from app.security.passwords import hash_password, verify_password

class UnknownEmail(Exception):
    """No account uses this email."""


class WrongPassword(Exception):
    """The account exists but the password does not match it."""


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
        """Return the matching user, or raise UnknownEmail or WrongPassword."""
        user = self._users.get_by_email(normalise_email(email))
        if user is None:
            raise UnknownEmail
        if not verify_password(password, user.password_hash):
            raise WrongPassword
        return user
