from datetime import UTC, datetime

import pytest

from app.repositories.events import EventRepository
from tests.integration.booking_helpers import book, booking_count, my_bookings, seats_left
from tests.integration.concurrency import send_together
from tests.integration.event_factory import event_body, in_days


def test_booking_takes_seats_and_records_everything(client, member, store_event, db_session):
    event = store_event(seats_available=10, price_paise=49950)
    before = datetime.now(UTC)

    response = book(client, member, event.id, {"tickets": 3})

    assert response.status_code == 201
    booking = response.json()
    assert booking["tickets"] == 3
    assert booking["total_price"] == 1498.5
    assert booking["status"] == "confirmed"
    assert before <= datetime.fromisoformat(booking["booked_at"]) <= datetime.now(UTC)
    assert booking["event"]["id"] == event.id
    assert booking["event"]["name"] == "Rock Night"
    assert seats_left(db_session, event.id) == 7
    assert my_bookings(client, member).json() == [booking]


def test_the_last_seats_can_be_booked(client, member, store_event, db_session):
    event = store_event(seats_available=2)

    assert book(client, member, event.id, {"tickets": 2}).status_code == 201
    assert seats_left(db_session, event.id) == 0


def test_the_total_keeps_the_price_paid_after_the_price_changes(client, member, admin, store_event):
    event = store_event(price_paise=10000)
    book(client, member, event.id, {"tickets": 2})
    changed = event_body(price=900)
    del changed["seats_available"]

    assert client.put(f"/api/events/{event.id}", headers=admin, json=changed).status_code == 200

    assert my_bookings(client, member).json()[0]["total_price"] == 200


@pytest.mark.parametrize(
    "body",
    [{"tickets": 0}, {"tickets": -1}, {"tickets": 1.5}, {"tickets": 2.0}, {"tickets": "2"}, {"tickets": True},
     {"tickets": None}],
    ids=str,
)
def test_rejects_anything_but_a_positive_whole_number(client, member, store_event, db_session, body):
    event = store_event(seats_available=10)

    response = book(client, member, event.id, body)

    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "Tickets must be a whole number of at least 1."
    assert seats_left(db_session, event.id) == 10


@pytest.mark.parametrize("body", [{}, {"tickets": 10**30}, {"tickets": 1, "total_price": 1}], ids=str)
def test_rejects_other_bad_bodies(client, member, store_event, db_session, body):
    event = store_event(seats_available=10)

    assert book(client, member, event.id, body).status_code == 422
    assert seats_left(db_session, event.id) == 10


@pytest.mark.parametrize(
    ("seats", "message"),
    [(0, "This event is sold out."), (1, "Only 1 seat is left."), (4, "Only 4 seats are left.")],
)
def test_cannot_book_more_than_the_seats_left(client, member, store_event, db_session, seats, message):
    event = store_event(seats_available=seats)

    response = book(client, member, event.id, {"tickets": 5})

    assert response.status_code == 409
    assert response.json() == {"detail": message}
    assert seats_left(db_session, event.id) == seats
    assert booking_count(db_session) == 0


def test_cannot_book_an_event_that_has_started(client, member, store_event, db_session):
    event = store_event(starts_at=in_days(-0.001), seats_available=10)

    response = book(client, member, event.id, {"tickets": 1})

    assert response.status_code == 409
    assert response.json() == {"detail": "This event has already started."}
    assert seats_left(db_session, event.id) == 10


def test_an_event_has_started_at_its_exact_start_time(store_event, db_session):
    event = store_event(seats_available=10)

    assert EventRepository(db_session).take_seats(event.id, 1, now=event.starts_at) is None


def test_missing_and_deleted_events_are_not_found(client, member, store_event):
    deleted = store_event(deleted_at=in_days(-1))

    assert book(client, member, deleted.id, {"tickets": 1}).status_code == 404
    assert book(client, member, 999, {"tickets": 1}).status_code == 404


def test_booking_requires_login(client, store_event, db_session):
    event = store_event(seats_available=10)

    assert book(client, {}, event.id, {"tickets": 1}).status_code == 401
    assert seats_left(db_session, event.id) == 10


def test_simultaneous_bookings_never_oversell(client, member, store_event, db_session, session_factory):
    event = store_event(seats_available=10)
    request = lambda: book(client, member, event.id, {"tickets": 2}).status_code

    statuses = send_together(session_factory, f"events WHERE id = {event.id}", [request] * 8)

    assert sorted(statuses) == [201] * 5 + [409] * 3
    assert seats_left(db_session, event.id) == 0
    assert booking_count(db_session) == 5
