"""Environment-based application settings."""

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

POSTGRESQL_SCHEMES = ("postgresql://", "postgres://")


class Settings(BaseSettings):
    """Values that differ between local development and hosting.

    Read from environment variables, with an optional `.env` file for local use.
    Nothing secret has a default, so a misconfigured deployment fails at startup.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        # Startup errors end up in hosting logs and must not echo secrets.
        hide_input_in_errors=True,
    )

    database_url: SecretStr
    jwt_secret: SecretStr = Field(min_length=32)
    access_token_minutes: int = Field(default=60, gt=0)

    @field_validator("database_url")
    @classmethod
    def require_postgresql(cls, value: SecretStr) -> SecretStr:
        """Accept both URL spellings that hosting providers hand out."""
        if not value.get_secret_value().startswith(POSTGRESQL_SCHEMES):
            raise ValueError("DATABASE_URL must be a PostgreSQL connection URL")
        return value
