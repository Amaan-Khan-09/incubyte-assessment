"""Alembic environment: migrates the database named by DATABASE_URL."""

from alembic import context
from sqlalchemy import create_engine, pool

from app import models  # noqa: F401  (registers the tables on Base.metadata)
from app.config import Settings
from app.database import Base, sqlalchemy_url

# Tests pass their own URL; `alembic upgrade head` reads the environment.
url = context.config.attributes.get("database_url") or Settings().database_url.get_secret_value()

engine = create_engine(sqlalchemy_url(url), poolclass=pool.NullPool)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
