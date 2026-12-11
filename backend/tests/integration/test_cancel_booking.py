import pytest
from sqlalchemy import text

from tests.integration.booking_helpers import book, booking_count, cancel, my_bookings, seats_left
from tests.integration.concurrency import send_together
from tests.integration.event_factory import in_days


@pytest.fixture
def event(store_event):
    return store_event(seats_available=10)


@pytest.fixture
def booking(client, member, event) -> dict:
    return book(client, member, event.id, {"tickets": 3}).json()


def start_event(db_session, event_id) -> None:
    db_session.execute(
        text("UPDATE events SET starts_at = :past WHERE id = :id"), {"past": in_days(-0.001), "id": event_id}
    )
    db_session.commit()


def test_cancelling_returns_the_seats(client, member, event, booking, db_session):
    response = cancel(client, member, booking["id"])

    assert response.status_code == 200
    assert response.json() == {**booking, "status": "cancelled"}
    assert seats_left(db_session, event.id) == 10
    assert my_bookings(client, member).json() == [response.json()]


def test_a_booking_cannot_be_cancelled_twice(client, member, event, booking, db_session):
    cancel(client, member, booking["id"])

    response = cancel(client, member, booking["id"])

    assert response.status_code == 409
    assert response.json() == {"detail": "This booking is already cancelled."}
    assert seats_left(db_session, event.id) == 10


def test_only_the_person_who_booked_may_cancel(client, admin, event, booking, db_session):
    # Even an administrator cannot cancel someone else's booking.
    response = cancel(client, admin, booking["id"])

    assert response.status_code == 403
    assert response.json() == {"detail": "You can only cancel your own bookings."}
    assert seats_left(db_session, event.id) == 7
    assert booking_count(db_session) == 1


def test_cannot_cancel_once_the_event_has_started(client, member, event, booking, db_session):
    start_event(db_session, event.id)

    response = cancel(client, member, booking["id"])

    assert response.status_code == 409
    assert response.json() == {"detail": "This event has already started, so the booking cannot be cancelled."}
    assert seats_left(db_session, event.id) == 7
    assert booking_count(db_session) == 1


def test_a_missing_booking_is_not_found(client, member):
    assert cancel(client, member, 999).status_code == 404


def test_requires_login(client, event, booking, db_session):
    assert cancel(client, {}, booking["id"]).status_code == 401
    assert seats_left(db_session, event.id) == 7


def test_simultaneous_cancellations_return_the_seats_once(
    client, member, event, booking, db_session, session_factory
):
    request = lambda: cancel(client, member, booking["id"]).status_code

    statuses = send_together(session_factory, f"bookings WHERE id = {booking['id']}", [request] * 8)

    assert sorted(statuses) == [200] + [409] * 7
    assert seats_left(db_session, event.id) == 10


def test_cancelling_and_booking_at_once_keeps_the_count_right(
    client, member, event, booking, db_session, session_factory
):
    calls = [lambda: cancel(client, member, booking["id"]).status_code] + [
        lambda: book(client, member, event.id, {"tickets": 1}).status_code
    ] * 5

    statuses = send_together(session_factory, f"events WHERE id = {event.id}", calls)

    assert statuses == [200] + [201] * 5
    assert seats_left(db_session, event.id) == 5
