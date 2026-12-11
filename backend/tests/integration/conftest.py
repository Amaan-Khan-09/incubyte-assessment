"""Fixtures for tests that use a real PostgreSQL database.

TEST_DATABASE_URL comes from the environment or backend/.env. Tables are emptied
between tests, so the database name must end in `_test`.
"""

from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import text

from app.config import Settings
from app.database import Base, create_session_factory
from app.main import create_app
from app.repositories.events import EventRepository
from app.repositories.users import UserRepository
from app.security.tokens import create_access_token
from tests.integration.event_factory import event_details
from tests.integration.api_helpers import JWT_SECRET

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class DatabaseTestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_ROOT / ".env", extra="ignore")

    test_database_url: str = ""


@pytest.fixture(scope="session")
def database_url() -> str:
    url = DatabaseTestSettings().test_database_url
    if not url:
        pytest.fail("Set TEST_DATABASE_URL (see .env.example).", pytrace=False)
    if not urlsplit(url).path.endswith("_test"):
        pytest.fail("TEST_DATABASE_URL must name a database ending in _test.", pytrace=False)
    return url


@pytest.fixture(scope="session")
def alembic_config(database_url) -> Config:
    config = Config(BACKEND_ROOT / "alembic.ini")
    config.attributes["database_url"] = database_url
    return config


@pytest.fixture(scope="session")
def session_factory(database_url, alembic_config):
    """A schema built by the real migrations, shared by the whole run."""
    command.upgrade(alembic_config, "head")
    factory = create_session_factory(database_url)
    yield factory
    factory.kw["bind"].dispose()


@pytest.fixture(autouse=True)
def empty_tables(session_factory):
    tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
    if tables:
        with session_factory.begin() as session:
            session.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture
def db_session(session_factory):
    with session_factory() as session:
        yield session


@pytest.fixture
def app(database_url):
    application = create_app(
        Settings(_env_file=None, database_url=database_url, jwt_secret=JWT_SECRET)
    )
    yield application
    application.state.session_factory.kw["bind"].dispose()


@pytest.fixture
def client(app):
    return TestClient(app)


@pytest.fixture
def headers_for(db_session):
    """Authorization headers for a newly stored account with the given role."""

    def make(role: str) -> dict:
        user = UserRepository(db_session).add(f"{role}@example.com", "unused-hash", role)
        db_session.commit()
        token = create_access_token(user.id, JWT_SECRET, timedelta(hours=1))
        return {"Authorization": f"Bearer {token}"}

    return make


@pytest.fixture
def admin(headers_for) -> dict:
    return headers_for("admin")


@pytest.fixture
def member(headers_for) -> dict:
    return headers_for("user")


@pytest.fixture
def store_event(db_session):
    """Insert an event directly, including ones the API would refuse (past dates)."""

    def store(**overrides):
        event = EventRepository(db_session).add(**event_details(**overrides))
        db_session.commit()
        return event

    return store
