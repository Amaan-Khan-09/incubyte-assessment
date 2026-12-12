import pytest
from sqlalchemy import select

from app.models import Event
from tests.integration.event_factory import event_body, in_days


def details(**overrides) -> dict:
    """A full replacement body: everything except the seat count."""
    body = event_body(**overrides)
    del body["seats_available"]
    return body


def stored(db_session, event_id) -> Event:
    db_session.expire_all()
    return db_session.scalar(select(Event).where(Event.id == event_id))


def test_an_admin_replaces_the_details_but_not_the_seats(client, admin, store_event, db_session):
    event = store_event(seats_available=7)
    body = details(code=" jazz2 ", name="Jazz", venue="Club", category="theatre", price=10.5)

    response = client.put(f"/api/events/{event.id}", headers=admin, json=body)

    assert response.status_code == 200
    updated = response.json()
    assert (updated["code"], updated["name"], updated["venue"]) == ("JAZZ2", "Jazz", "Club")
    assert (updated["category"], updated["price"], updated["seats_available"]) == ("theatre", 10.5, 7)
    assert stored(db_session, event.id).price_paise == 1050


@pytest.mark.parametrize(
    "body",
    [details() | {"seats_available": 5}, {"name": "Only a name"}, details(category="circus")],
    ids=["seats", "partial", "bad-category"],
)
def test_rejects_seat_changes_partial_and_invalid_bodies(client, admin, store_event, db_session, body):
    event = store_event(name="Original")

    response = client.put(f"/api/events/{event.id}", headers=admin, json=body)

    assert response.status_code == 422
    assert stored(db_session, event.id).name == "Original"


def test_cannot_take_another_events_code(client, admin, store_event, db_session):
    store_event(code="TAKEN")
    event = store_event(code="MINE", name="Original")

    response = client.put(f"/api/events/{event.id}", headers=admin, json=details(code="taken"))

    assert response.status_code == 409
    assert stored(db_session, event.id).code == "MINE"
    assert stored(db_session, event.id).name == "Original"


def test_cannot_move_an_event_into_the_past(client, admin, store_event):
    event = store_event()
    body = details(starts_at=in_days(-1).isoformat())

    assert client.put(f"/api/events/{event.id}", headers=admin, json=body).status_code == 422


STARTED = {"detail": "This event has already started and can no longer be changed."}


@pytest.mark.parametrize("new_start", [None, "future"], ids=["same date", "moved to the future"])
def test_a_started_event_cannot_be_changed(client, admin, store_event, db_session, new_start):
    event = store_event(name="Original", starts_at=in_days(-0.001))
    starts_at = event.starts_at if new_start is None else in_days(5)
    body = details(name="Changed", starts_at=starts_at.isoformat())

    response = client.put(f"/api/events/{event.id}", headers=admin, json=body)

    assert response.status_code == 409
    assert response.json() == STARTED
    assert stored(db_session, event.id).name == "Original"


def test_a_started_event_cannot_be_given_more_seats(client, admin, store_event, db_session):
    event = store_event(starts_at=in_days(-0.001), seats_available=10)

    response = client.post(f"/api/events/{event.id}/add-seats", headers=admin, json={"seats": 5})

    assert response.status_code == 409
    assert response.json() == STARTED
    assert stored(db_session, event.id).seats_available == 10


def test_deleting_hides_the_event_keeps_its_row_and_reserves_its_code(client, admin, member, store_event, db_session):
    event = store_event(code="ROCK1")

    response = client.delete(f"/api/events/{event.id}", headers=admin)

    assert response.status_code == 204
    assert client.get("/api/events", headers=member).json() == []
    assert client.get("/api/events/search", headers=member).json() == []
    assert stored(db_session, event.id).deleted_at is not None
    assert client.post("/api/events", headers=admin, json=event_body(code="rock1")).status_code == 409


@pytest.mark.parametrize("method", ["put", "delete"])
def test_missing_and_deleted_events_are_not_found(client, admin, store_event, method):
    deleted = store_event(deleted_at=in_days(-1))
    options = {"json": details()} if method == "put" else {}

    for event_id in (deleted.id, 999):
        response = client.request(method, f"/api/events/{event_id}", headers=admin, **options)
        assert response.status_code == 404
        assert response.json() == {"detail": "Event not found."}


@pytest.mark.parametrize("event_id", ["0", "-1", "abc", "99999999999"])
def test_impossible_ids_are_a_client_error(client, admin, event_id):
    assert client.delete(f"/api/events/{event_id}", headers=admin).status_code == 422


@pytest.mark.parametrize("method", ["put", "delete"])
def test_only_an_admin_may_change_events(client, member, store_event, db_session, method):
    event = store_event(name="Original")
    options = {"json": details(name="Hijacked")} if method == "put" else {}

    assert client.request(method, f"/api/events/{event.id}", **options).status_code == 401
    assert client.request(method, f"/api/events/{event.id}", headers=member, **options).status_code == 403
    assert stored(db_session, event.id).name == "Original"
    assert stored(db_session, event.id).deleted_at is None
