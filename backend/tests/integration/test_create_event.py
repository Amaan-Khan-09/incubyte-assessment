from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import pytest

from app.repositories.events import EventRepository
from tests.integration.event_factory import event_body, in_days

EVENTS = "/api/events"


def stored_events(db_session):
    return EventRepository(db_session).find_upcoming(in_days(-3650))


def test_an_admin_creates_an_event(client, admin, db_session):
    starts_at = "2030-06-01T19:30:00+05:30"

    response = client.post(EVENTS, headers=admin, json=event_body(starts_at=starts_at))

    assert response.status_code == 201
    body = response.json()
    assert body == {
        "id": 1,
        "code": "ROCK1",
        "name": "Rock Night",
        "venue": "Town Hall",
        "category": "concert",
        "starts_at": body["starts_at"],
        "price": 499.5,
        "seats_available": 100,
    }
    assert datetime.fromisoformat(body["starts_at"]) == datetime.fromisoformat(starts_at)
    assert stored_events(db_session)[0].price_paise == 49950


def test_text_is_trimmed_and_the_code_uppercased(client, admin):
    body = event_body(code="  rock1 ", name="  Rock Night ", venue=" Town Hall ")

    created = client.post(EVENTS, headers=admin, json=body).json()

    assert (created["code"], created["name"], created["venue"]) == ("ROCK1", "Rock Night", "Town Hall")


@pytest.mark.parametrize("price, paise", [(0, 0), (0.29, 29), ("1234.56", 123456)])
def test_prices_convert_to_paise_exactly(client, admin, db_session, price, paise):
    assert client.post(EVENTS, headers=admin, json=event_body(price=price)).status_code == 201
    assert stored_events(db_session)[0].price_paise == paise


def test_an_event_may_start_with_no_seats(client, admin):
    assert client.post(EVENTS, headers=admin, json=event_body(seats_available=0)).status_code == 201


def test_only_an_admin_may_create(client, member, db_session):
    assert client.post(EVENTS, json=event_body()).status_code == 401
    assert client.post(EVENTS, headers=member, json=event_body()).status_code == 403
    assert stored_events(db_session) == []


@pytest.mark.parametrize("code", ["ROCK1", "rock1", " Rock1 "])
def test_a_code_cannot_be_used_twice(client, admin, db_session, code):
    client.post(EVENTS, headers=admin, json=event_body())

    response = client.post(EVENTS, headers=admin, json=event_body(code=code, name="Another"))

    assert response.status_code == 409
    assert response.json() == {"detail": "An event with this code already exists."}
    assert len(stored_events(db_session)) == 1


def test_an_event_cannot_be_created_in_the_past(client, admin, db_session):
    body = event_body(starts_at=in_days(-0.001).isoformat())

    response = client.post(EVENTS, headers=admin, json=body)

    assert response.status_code == 422
    assert response.json() == {"detail": "The event must start in the future."}
    assert stored_events(db_session) == []


@pytest.mark.parametrize(
    "overrides",
    [
        {"code": "   "},
        {"code": "x" * 33},
        {"name": ""},
        {"name": "x" * 201},
        {"name": "Rock\x00Night"},
        {"venue": " "},
        {"category": "circus"},
        {"starts_at": "2030-06-01T19:30:00"},
        {"starts_at": "soon"},
        {"price": -1},
        {"price": 9.999},
        {"price": 10_000_001},
        {"seats_available": -1},
        {"seats_available": 2.5},
        {"seats_available": "10"},
        {"seats_available": True},
        {"seats_available": 1_000_001},
        {"id": 77},
    ],
    ids=str,
)
def test_invalid_details_are_rejected(client, admin, db_session, overrides):
    response = client.post(EVENTS, headers=admin, json=event_body(**overrides))

    assert response.status_code == 422
    assert stored_events(db_session) == []


def test_simultaneous_creations_with_one_code_give_one_event(client, admin):
    def create(_):
        return client.post(EVENTS, headers=admin, json=event_body()).status_code

    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(create, range(8)))

    assert sorted(statuses) == [201] + [409] * 7
