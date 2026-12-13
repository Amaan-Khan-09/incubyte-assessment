"""The database itself guarantees each event an id and a code of its own."""

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from tests.integration.event_factory import event_body

COLUMNS = "code, name, venue, category, starts_at, price_paise, seats_available"


def insert(db_session, code, event_id=None) -> int:
    """Insert past the application's own checks, with or without an id."""
    id_column, id_value = ("id, ", ":id, ") if event_id is not None else ("", "")
    statement = text(
        f"INSERT INTO events ({id_column}{COLUMNS}) "
        f"VALUES ({id_value}:code, 'Name', 'Venue', 'other', now(), 0, 1) RETURNING id"
    )
    return db_session.scalar(statement, {"code": code, "id": event_id})


def test_the_database_generates_a_different_id_for_each_event(db_session):
    first, second = insert(db_session, "A1"), insert(db_session, "A2")

    assert isinstance(first, int) and isinstance(second, int)
    assert first != second


@pytest.mark.parametrize(
    ("code", "event_id"), [(None, None), ("TAKEN", None), ("B2", 500)], ids=["null-code", "used-code", "used-id"]
)
def test_the_database_refuses_a_missing_or_repeated_identity(db_session, code, event_id):
    insert(db_session, "TAKEN", event_id=500)

    with pytest.raises(IntegrityError):
        insert(db_session, code, event_id=event_id)


def test_an_id_cannot_be_null(db_session):
    statement = text(f"INSERT INTO events (id, {COLUMNS}) VALUES (NULL, 'C1', 'N', 'V', 'other', now(), 0, 1)")

    with pytest.raises(IntegrityError):
        db_session.execute(statement)


@pytest.mark.parametrize("body", [{"id": 99}, {"code": None}, {"code": "   "}], ids=str)
def test_the_api_never_accepts_an_id_or_an_empty_code(client, admin, body):
    response = client.post("/api/events", headers=admin, json=event_body(**body))

    assert response.status_code == 422
