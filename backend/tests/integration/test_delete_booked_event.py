import pytest
from sqlalchemy import text

from tests.integration.booking_helpers import book, booking_count, cancel, my_bookings
from tests.integration.concurrency import send_together

REFUSAL = {"detail": "This event has confirmed bookings, so it cannot be deleted."}


@pytest.fixture
def event(store_event):
    return store_event(seats_available=10)


def deleted(db_session, event_id) -> bool:
    db_session.rollback()
    query = text("SELECT deleted_at IS NOT NULL FROM events WHERE id = :id")
    return db_session.scalar(query, {"id": event_id})


def test_an_event_with_a_confirmed_booking_cannot_be_deleted(client, admin, member, event, db_session):
    book(client, member, event.id, {"tickets": 1})

    response = client.delete(f"/api/events/{event.id}", headers=admin)

    assert response.status_code == 409
    assert response.json() == REFUSAL
    assert not deleted(db_session, event.id)


def test_once_cancelled_the_event_can_be_deleted_and_history_stays(client, admin, member, event, db_session):
    booking = book(client, member, event.id, {"tickets": 1}).json()
    cancel(client, member, booking["id"])

    assert client.delete(f"/api/events/{event.id}", headers=admin).status_code == 204

    assert my_bookings(client, member).json() == [{**booking, "status": "cancelled"}]


def test_an_event_is_never_deleted_while_being_booked(client, admin, member, event, db_session, session_factory):
    calls = [lambda: book(client, member, event.id, {"tickets": 1}).status_code] * 4 + [
        lambda: client.delete(f"/api/events/{event.id}", headers=admin).status_code
    ]

    statuses = send_together(session_factory, f"events WHERE id = {event.id}", calls)

    # Either the delete got there first and every booking missed, or it was refused.
    if deleted(db_session, event.id):
        assert statuses == [404] * 4 + [204]
        assert booking_count(db_session) == 0
    else:
        assert statuses == [201] * 4 + [409]
        assert booking_count(db_session) == 4
