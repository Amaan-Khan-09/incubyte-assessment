"""Fixtures for tests that use a real PostgreSQL database.

TEST_DATABASE_URL comes from the environment or backend/.env. Tables are emptied
between tests, so the database name must end in `_test`.
"""

from pathlib import Path
from urllib.parse import urlsplit

import pytest
from alembic import command
from alembic.config import Config
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import text

from app.database import Base, create_session_factory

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
