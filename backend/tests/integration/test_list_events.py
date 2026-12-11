from datetime import datetime

from tests.integration.event_factory import in_days


def test_lists_upcoming_events_soonest_first(client, member, store_event):
    store_event(code="LATER", starts_at=in_days(60))
    store_event(code="PAST", starts_at=in_days(-1))
    store_event(code="SOON", starts_at=in_days(1))
    store_event(code="GONE", deleted_at=in_days(-2))

    response = client.get("/api/events", headers=member)

    assert response.status_code == 200
    events = response.json()
    assert [event["code"] for event in events] == ["SOON", "LATER"]
    assert datetime.fromisoformat(events[0]["starts_at"]).tzinfo is not None
    assert events[0]["price"] == 499.5


def test_is_empty_when_nothing_is_planned(client, member):
    assert client.get("/api/events", headers=member).json() == []


def test_requires_login(client):
    assert client.get("/api/events").status_code == 401
