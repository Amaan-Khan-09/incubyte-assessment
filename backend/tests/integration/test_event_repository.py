import pytest
from sqlalchemy.exc import IntegrityError

from app.repositories.events import DuplicateEventCode, EventRepository
from tests.integration.event_factory import event_details, in_days


def test_stores_an_event(db_session):
    events = EventRepository(db_session)

    added = events.add(**event_details())
    db_session.commit()

    assert events.get(added.id).name == "Rock Night"
    assert added.starts_at.tzinfo is not None
    assert added.deleted_at is None


def test_database_refuses_a_repeated_code(db_session):
    events = EventRepository(db_session)
    events.add(**event_details())
    db_session.commit()

    with pytest.raises(DuplicateEventCode):
        events.add(**event_details(name="Another"))


@pytest.mark.parametrize(
    "bad_value",
    [{"seats_available": -1}, {"price_paise": -1}, {"category": "circus"}],
    ids=["negative-seats", "negative-price", "unknown-category"],
)
def test_database_refuses_impossible_values(db_session, bad_value):
    with pytest.raises(IntegrityError):
        EventRepository(db_session).add(**event_details(**bad_value))


def test_a_deleted_event_is_not_found_and_keeps_its_code(db_session):
    events = EventRepository(db_session)
    event = events.add(**event_details())
    event.deleted_at = in_days(0)
    db_session.commit()

    assert events.get(event.id) is None
    assert events.find_upcoming(in_days(0)) == []
    with pytest.raises(DuplicateEventCode):
        events.add(**event_details())


def test_upcoming_means_not_yet_started_soonest_first(db_session):
    events = EventRepository(db_session)
    events.add(**event_details(code="LATER", starts_at=in_days(60)))
    events.add(**event_details(code="PAST", starts_at=in_days(-1)))
    events.add(**event_details(code="NOW", starts_at=in_days(0)))
    events.add(**event_details(code="SOON", starts_at=in_days(1)))
    db_session.commit()
    now = events.get(3).starts_at

    assert [event.code for event in events.find_upcoming(now)] == ["SOON", "LATER"]
