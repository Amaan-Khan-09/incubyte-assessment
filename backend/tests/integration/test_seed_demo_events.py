from datetime import datetime, time, timedelta

import pytest
from sqlalchemy import func, select

from app.models import Event
from app.seed_demo_events import INDIA, main, seed_demo_events

# Just after midnight tomorrow, so that even that day's events are still to come.
NOW = datetime.combine(datetime.now(INDIA).date() + timedelta(days=1), time(0, 1), INDIA)


def stored(db_session) -> list[Event]:
    db_session.expire_all()
    return list(db_session.scalars(select(Event).order_by(Event.code)))


def snapshot(db_session) -> list[tuple]:
    return [
        (e.id, e.code, e.name, e.venue, e.category, e.starts_at, e.price_paise, e.seats_available, e.deleted_at)
        for e in stored(db_session)
    ]


@pytest.fixture
def seeded(db_session) -> list[Event]:
    seed_demo_events(db_session, NOW)
    return stored(db_session)


def test_seeds_at_least_twenty_events_in_every_category(seeded):
    assert len(seeded) >= 20
    assert {event.category for event in seeded} == {
        "concert", "conference", "sports", "theatre", "workshop", "exhibition", "comedy", "festival"
    }


def test_two_events_are_on_the_day_of_seeding(seeded):
    today = [event for event in seeded if event.starts_at.astimezone(INDIA).date() == NOW.date()]

    assert len(today) == 2


def test_an_event_whose_time_has_passed_is_not_added(db_session):
    late = NOW.replace(hour=23, minute=59)

    added, skipped = seed_demo_events(db_session, late)

    assert skipped == 2
    assert all(event.starts_at > late for event in stored(db_session))

    # The next morning they can be added, dated for that day.
    assert seed_demo_events(db_session, NOW + timedelta(days=1)) == (2, added)


def test_every_event_has_its_own_id_and_code_and_complete_details(seeded):
    assert len({event.id for event in seeded}) == len(seeded)
    assert len({event.code for event in seeded}) == len(seeded)
    for event in seeded:
        assert event.id and event.code and event.name and event.venue and event.starts_at
        assert isinstance(event.seats_available, int) and event.seats_available >= 0


def test_includes_free_nearly_full_and_sold_out_examples(seeded):
    assert any(event.price_paise == 0 for event in seeded)
    assert any(0 < event.seats_available <= 10 for event in seeded)
    assert any(event.seats_available == 0 for event in seeded)
    assert len({event.price_paise for event in seeded}) >= 10
    assert len({event.seats_available for event in seeded}) >= 10


def test_every_seeded_event_is_listed_as_upcoming(client, member, seeded):
    listed = client.get("/api/events", headers=member).json()

    assert sorted(event["code"] for event in listed) == [event.code for event in seeded]


def test_seeding_twice_changes_nothing(db_session):
    added, skipped = seed_demo_events(db_session, NOW)
    first = snapshot(db_session)

    again = seed_demo_events(db_session, NOW + timedelta(hours=1))

    assert again == (0, added) and skipped == 0
    assert snapshot(db_session) == first


def test_an_existing_event_with_a_seed_code_is_left_alone(db_session, store_event):
    store_event(code="CON-101", name="Mine", seats_available=7)
    store_event(code="CNF-201", name="Removed", deleted_at=func.now())
    before = snapshot(db_session)

    added, skipped = seed_demo_events(db_session, NOW)

    assert skipped == 2 and added >= 18
    assert [row for row in snapshot(db_session) if row[1] in {"CON-101", "CNF-201"}] == sorted(
        before, key=lambda row: row[1]
    )


def test_starting_and_using_the_app_seeds_nothing(client, admin):
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/events", headers=admin).json() == []


def test_the_command_reports_what_it_did(database_url, session_factory, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", "a-secret-long-enough-for-settings!")

    main()
    main()

    first, second = capsys.readouterr().out.strip().splitlines()
    assert first.startswith("Added ") and "demo events" in first
    assert second.startswith("Added 0 demo events")
