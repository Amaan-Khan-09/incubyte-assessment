"""Create the administrator account.

Usage: set ADMIN_EMAIL and ADMIN_PASSWORD, then run `python -m app.seed_admin`.
Public registration can never create an admin; this command is the only way.
"""

from pydantic import SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.orm import Session

from app.config import Settings
from app.database import create_session_factory
from app.models import ROLE_ADMIN
from app.repositories.users import UserRepository
from app.schemas.auth import RegisterRequest
from app.services.auth import AuthService, normalise_email


class SeedError(Exception):
    """The admin account could not be created safely."""


class AdminSeedSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    admin_email: str = ""
    admin_password: SecretStr = SecretStr("")


def seed_admin(session: Session, email: str, password: str) -> bool:
    """Create the admin. Return False if that admin already exists."""
    try:
        account = RegisterRequest(email=email.strip(), password=password)
    except ValidationError as error:
        reasons = "; ".join(f"{item['loc'][0]}: {item['msg']}" for item in error.errors())
        raise SeedError(reasons) from None

    existing = UserRepository(session).get_by_email(normalise_email(account.email))
    if existing is None:
        AuthService(session).register(account.email, account.password, role=ROLE_ADMIN)
        return True
    if existing.role == ROLE_ADMIN:
        return False
    raise SeedError("An ordinary account already uses this email. Choose another ADMIN_EMAIL.")


def main() -> None:
    admin = AdminSeedSettings()
    password = admin.admin_password.get_secret_value()
    if not admin.admin_email or not password:
        raise SystemExit("Set ADMIN_EMAIL and ADMIN_PASSWORD first.")

    factory = create_session_factory(Settings().database_url.get_secret_value())
    try:
        with factory() as session:
            created = seed_admin(session, admin.admin_email, password)
    except SeedError as error:
        raise SystemExit(f"Admin not created. {error}") from None
    finally:
        factory.kw["bind"].dispose()
    print("Admin account created." if created else "Admin account already exists; nothing changed.")


if __name__ == "__main__":
    main()
