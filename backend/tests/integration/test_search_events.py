from datetime import timedelta

import pytest

from tests.integration.event_factory import in_days

SEARCH = "/api/events/search"
FIRST, SECOND, THIRD = in_days(10), in_days(20), in_days(30)


@pytest.fixture(autouse=True)
def catalogue(store_event):
    store_event(code="ROCK", name="Rock Night", venue="Town Hall", category="concert", price_paise=50000, starts_at=FIRST)
    store_event(code="PYCON", name="PyCon India", venue="Expo Centre", category="conference", price_paise=250000, starts_at=SECOND)
    store_event(code="FINAL", name="Cup Final", venue="City Stadium", category="sports", price_paise=0, starts_at=THIRD)
    store_event(code="OLD", name="Rock Reunion", venue="Town Hall", category="concert", starts_at=in_days(-5))
    store_event(code="GONE", name="Rock Cancelled", venue="Town Hall", category="concert", deleted_at=in_days(-1))


@pytest.fixture
def search(client, member):
    def run(**params) -> list[str]:
        response = client.get(SEARCH, headers=member, params=params)
        assert response.status_code == 200, response.text
        return [event["code"] for event in response.json()]

    return run


def test_without_filters_returns_every_upcoming_event(search):
    assert search() == ["ROCK", "PYCON", "FINAL"]


@pytest.mark.parametrize(
    "params, expected",
    [
        ({"name": "rock"}, ["ROCK"]),
        ({"name": "CON"}, ["PYCON"]),
        ({"venue": "  stadium "}, ["FINAL"]),
        ({"category": "conference"}, ["PYCON"]),
        ({"min_price": "500"}, ["ROCK", "PYCON"]),
        ({"max_price": "500"}, ["ROCK", "FINAL"]),
        ({"min_price": "500", "max_price": "500"}, ["ROCK"]),
        ({"max_price": "0"}, ["FINAL"]),
        ({"name": "rock", "category": "sports"}, []),
        ({"venue": "hall", "category": "concert", "max_price": "600"}, ["ROCK"]),
    ],
    ids=str,
)
def test_filters_combine_with_and(search, params, expected):
    assert search(**params) == expected


def test_date_range_includes_both_ends(search):
    assert search(date_from=SECOND.isoformat()) == ["PYCON", "FINAL"]
    assert search(date_to=SECOND.isoformat()) == ["ROCK", "PYCON"]
    assert search(date_from=SECOND.isoformat(), date_to=SECOND.isoformat()) == ["PYCON"]
    assert search(date_from=(SECOND + timedelta(seconds=1)).isoformat()) == ["FINAL"]


def test_never_returns_past_events(search):
    assert "OLD" not in search(date_from=in_days(-30).isoformat())


@pytest.mark.parametrize("wildcard", ["%", "_", "\\"])
def test_wildcard_characters_are_searched_for_literally(search, store_event, wildcard):
    store_event(code="ODD", name=f"100{wildcard} Fun")

    assert search(name=wildcard) == ["ODD"]


@pytest.mark.parametrize(
    "params, message",
    [
        ({"min_price": "10", "max_price": "5"}, "The minimum price is higher than the maximum price."),
        ({"date_from": SECOND.isoformat(), "date_to": FIRST.isoformat()}, "The start date is after the end date."),
    ],
)
def test_rejects_a_backwards_range(client, member, params, message):
    response = client.get(SEARCH, headers=member, params=params)

    assert response.status_code == 422
    assert response.json() == {"detail": message}


@pytest.mark.parametrize(
    "params",
    [
        {"category": "circus"},
        {"date_from": "2030-01-01T10:00:00"},
        {"date_to": "tomorrow"},
        {"min_price": "-1"},
        {"max_price": "cheap"},
        {"name": "a\x00b"},
        {"venue": "x" * 201},
    ],
    ids=str,
)
def test_rejects_invalid_filters(client, member, params):
    assert client.get(SEARCH, headers=member, params=params).status_code == 422


def test_requires_login(client):
    assert client.get(SEARCH).status_code == 401
