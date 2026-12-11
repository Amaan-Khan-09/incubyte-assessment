import pytest
from sqlalchemy.exc import IntegrityError

from app.repositories.users import DuplicateEmail, UserRepository


def test_stores_a_user_and_finds_them_by_email_and_id(db_session):
    users = UserRepository(db_session)

    added = users.add("asha@example.com", "stored-hash")
    db_session.commit()

    assert added.id is not None
    assert added.role == "user"
    assert added.created_at.tzinfo is not None
    assert users.get_by_email("asha@example.com").id == added.id
    assert users.get(added.id).email == "asha@example.com"


def test_returns_none_for_an_unknown_user(db_session):
    users = UserRepository(db_session)

    assert users.get_by_email("nobody@example.com") is None
    assert users.get(999) is None


def test_database_refuses_a_second_account_for_an_email(db_session):
    users = UserRepository(db_session)
    users.add("asha@example.com", "stored-hash")
    db_session.commit()

    with pytest.raises(DuplicateEmail):
        users.add("asha@example.com", "another-hash")


def test_database_refuses_an_unknown_role(db_session):
    with pytest.raises(IntegrityError):
        UserRepository(db_session).add("asha@example.com", "stored-hash", role="owner")
