"""Database connection setup."""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    metadata = MetaData()


def sqlalchemy_url(url: str) -> str:
    raise NotImplementedError


def create_session_factory(url: str):
    raise NotImplementedError
