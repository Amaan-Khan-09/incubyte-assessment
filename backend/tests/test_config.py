"""Configuration comes from the environment, so one build runs locally and hosted."""

import pytest
from pydantic import ValidationError

from app.config import Settings

DATABASE_URL = "postgresql://user:password@db.example.com:5432/tickets"
JWT_SECRET = "a-test-secret-that-is-32-chars-long"


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("JWT_SECRET", raising=False)


def load_settings() -> Settings:
    """Load from environment variables only, ignoring any developer .env file."""
    return Settings(_env_file=None)


def test_reads_values_from_environment_variables(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)

    settings = load_settings()

    assert settings.database_url.get_secret_value() == DATABASE_URL
    assert settings.jwt_secret.get_secret_value() == JWT_SECRET


@pytest.mark.parametrize("missing", ["DATABASE_URL", "JWT_SECRET"])
def test_refuses_to_start_when_a_required_value_is_missing(monkeypatch, missing):
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)
    monkeypatch.delenv(missing)

    with pytest.raises(ValidationError):
        load_settings()


def test_rejects_a_jwt_secret_shorter_than_32_characters(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("JWT_SECRET", "too-short")

    with pytest.raises(ValidationError):
        load_settings()


def test_rejects_a_database_that_is_not_postgresql(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///tickets.db")
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)

    with pytest.raises(ValidationError):
        load_settings()


def test_does_not_expose_secrets_when_printed(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)

    printed = repr(load_settings())

    assert "jwt_secret" in printed
    assert "password" not in printed
    assert JWT_SECRET not in printed


def test_does_not_leak_a_rejected_database_password_in_the_error(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "mysql://user:hunter2@db.example.com/tickets")
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)

    with pytest.raises(ValidationError) as error:
        load_settings()

    assert "hunter2" not in str(error.value)


def test_access_tokens_last_60_minutes_unless_configured(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    monkeypatch.setenv("JWT_SECRET", JWT_SECRET)
    monkeypatch.delenv("ACCESS_TOKEN_MINUTES", raising=False)
    assert load_settings().access_token_minutes == 60

    monkeypatch.setenv("ACCESS_TOKEN_MINUTES", "15")
    assert load_settings().access_token_minutes == 15

    monkeypatch.setenv("ACCESS_TOKEN_MINUTES", "0")
    with pytest.raises(ValidationError):
        load_settings()
