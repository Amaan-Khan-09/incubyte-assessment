from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import select

from app.models import Event
from tests.integration.event_factory import in_days


def seats(db_session, event_id) -> int:
    db_session.expire_all()
    return db_session.scalar(select(Event.seats_available).where(Event.id == event_id))


def add(client, headers, event_id, body):
    return client.post(f"/api/events/{event_id}/add-seats", headers=headers, json=body)


def test_an_admin_adds_seats(client, admin, store_event, db_session):
    event = store_event(seats_available=10)

    response = add(client, admin, event.id, {"seats": 50})

    assert response.status_code == 200
    assert response.json()["seats_available"] == 60
    assert seats(db_session, event.id) == 60


@pytest.mark.parametrize(
    "body",
    [{"seats": 0}, {"seats": -5}, {"seats": 2.5}, {"seats": "50"}, {"seats": True}, {"seats": 1_000_001}, {}],
    ids=str,
)
def test_rejects_anything_but_a_positive_whole_number(client, admin, store_event, db_session, body):
    event = store_event(seats_available=10)

    assert add(client, admin, event.id, body).status_code == 422
    assert seats(db_session, event.id) == 10


def test_an_event_cannot_exceed_the_seat_limit(client, admin, store_event, db_session):
    event = store_event(seats_available=999_999)

    response = add(client, admin, event.id, {"seats": 2})

    assert response.status_code == 422
    assert response.json() == {"detail": "An event cannot have more than 1,000,000 seats."}
    assert seats(db_session, event.id) == 999_999


def test_missing_and_deleted_events_are_not_found(client, admin, store_event):
    deleted = store_event(deleted_at=in_days(-1))

    assert add(client, admin, deleted.id, {"seats": 1}).status_code == 404
    assert add(client, admin, 999, {"seats": 1}).status_code == 404


def test_only_an_admin_may_add_seats(client, member, store_event, db_session):
    event = store_event(seats_available=10)

    assert add(client, {}, event.id, {"seats": 1}).status_code == 401
    assert add(client, member, event.id, {"seats": 1}).status_code == 403
    assert seats(db_session, event.id) == 10


def test_simultaneous_additions_are_all_counted(client, admin, store_event, db_session):
    event = store_event(seats_available=0)

    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(lambda _: add(client, admin, event.id, {"seats": 5}).status_code, range(20)))

    assert statuses == [200] * 20
    assert seats(db_session, event.id) == 100
