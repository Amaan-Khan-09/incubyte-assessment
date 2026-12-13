from datetime import date, timedelta

import pytest
from sqlalchemy import func, select

from app.models import Event
from app.seed_demo_events import main, seed_demo_events

TODAY = date.today()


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
    seed_demo_events(db_session, TODAY)
    return stored(db_session)


def test_seeds_at_least_twenty_events_in_every_category(seeded):
    assert len(seeded) >= 20
    assert {event.category for event in seeded} == {"concert", "conference", "sports", "theatre", "other"}


def test_extra_kinds_of_event_are_filed_under_other(seeded):
    other = " ".join(event.name for event in seeded if event.category == "other")

    for kind in ("Workshop", "Exhibition", "Comedy", "Festival"):
        assert kind in other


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
    added, skipped = seed_demo_events(db_session, TODAY)
    first = snapshot(db_session)

    again = seed_demo_events(db_session, TODAY + timedelta(days=3))

    assert again == (0, added) and skipped == 0
    assert snapshot(db_session) == first


def test_an_existing_event_with_a_seed_code_is_left_alone(db_session, store_event):
    store_event(code="CON-101", name="Mine", seats_available=7)
    store_event(code="CNF-201", name="Removed", deleted_at=func.now())
    before = snapshot(db_session)

    added, skipped = seed_demo_events(db_session, TODAY)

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
    assert first.startswith("Added ") and first.endswith("skipped 0 that already existed.")
    assert second.startswith("Added 0 demo events")
