"""Dates at the edge of what Python and PostgreSQL can hold, and time zones."""

from datetime import datetime, timedelta

import pytest

from tests.integration.event_factory import event_body, in_days


@pytest.mark.parametrize(
    "starts_at",
    ["2101-01-01T00:00:00Z", "9999-12-31T23:00:00Z", "9999-12-31T23:59:59-12:00"],
)
def test_rejects_dates_beyond_2100(client, admin, starts_at):
    response = client.post("/api/events", headers=admin, json=event_body(starts_at=starts_at))

    assert response.status_code == 422
    assert client.get("/api/events", headers=admin).json() == []


def test_accepts_the_last_moment_of_2100(client, admin):
    body = event_body(starts_at="2100-12-31T23:59:59Z")

    assert client.post("/api/events", headers=admin, json=body).status_code == 201


def test_times_are_returned_in_utc(client, admin, store_event):
    store_event(code="STORED", starts_at=in_days(1))
    client.post("/api/events", headers=admin, json=event_body(starts_at="2030-06-01T19:30:00+05:30"))

    events = client.get("/api/events", headers=admin).json()

    offsets = {datetime.fromisoformat(event["starts_at"]).utcoffset() for event in events}
    assert offsets == {timedelta(0)}
