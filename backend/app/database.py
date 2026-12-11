"""Database connection setup."""

from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Predictable constraint names, so code and migrations can refer to them.
NAMING_CONVENTION = {
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "ix": "ix_%(table_name)s_%(column_0_name)s",
}


class Base(DeclarativeBase):
    """Parent of every table model."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def sqlalchemy_url(url: str) -> str:
    """Point any PostgreSQL URL spelling at the psycopg 3 driver."""
    _, separator, rest = url.partition("://")
    return f"postgresql+psycopg{separator}{rest}"


def create_session_factory(url: str) -> sessionmaker[Session]:
    """Create a connection pool and a factory for sessions that use it."""
    # pool_pre_ping replaces connections that a hosted database has dropped.
    engine = create_engine(sqlalchemy_url(url), pool_pre_ping=True)
    return sessionmaker(engine, expire_on_commit=False)
