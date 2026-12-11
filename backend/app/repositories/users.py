"""Storage and lookup of users."""


class DuplicateEmail(Exception):
    """An account already uses this email address."""


class UserRepository:
    def __init__(self, session) -> None:
        self._session = session

    def add(self, email: str, password_hash: str, role: str = "user"):
        raise NotImplementedError

    def get(self, user_id: int):
        raise NotImplementedError

    def get_by_email(self, email: str):
        raise NotImplementedError
