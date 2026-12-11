from alembic import command
from sqlalchemy import inspect


def table_names(session_factory) -> set[str]:
    return set(inspect(session_factory.kw["bind"]).get_table_names())


def test_migrations_create_the_users_table(session_factory):
    assert "users" in table_names(session_factory)


def test_migrations_match_the_models(session_factory, alembic_config):
    # Raises if a model changed without a matching migration.
    command.check(alembic_config)


def test_migrations_can_be_rolled_back_and_reapplied(session_factory, alembic_config):
    command.downgrade(alembic_config, "base")
    assert "users" not in table_names(session_factory)

    command.upgrade(alembic_config, "head")
    assert "users" in table_names(session_factory)


def test_migrations_create_the_bookings_table(session_factory):
    assert "bookings" in table_names(session_factory)
