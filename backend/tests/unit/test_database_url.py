import pytest

from app.database import sqlalchemy_url


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg"])
def test_every_provider_spelling_selects_the_psycopg_driver(scheme):
    url = f"{scheme}://user:p%40ss@db.example.com:5432/tickets?sslmode=require"

    assert sqlalchemy_url(url) == (
        "postgresql+psycopg://user:p%40ss@db.example.com:5432/tickets?sslmode=require"
    )
