"""Add the demo catalogue: `python -m app.seed_demo_events`.

Opt-in only. Nothing in the app, the migrations or the hosting steps runs it.
Running it again adds nothing: an event whose code is already used, even by a
deleted event, is left exactly as it is.
"""

from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy.orm import Session

from app.config import Settings
from app.database import create_session_factory
from app.demo_events import DEMO_EVENTS, DemoEvent
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate

INDIA = timezone(timedelta(hours=5, minutes=30))


def seed_demo_events(session: Session, today: date) -> tuple[int, int]:
    """Add the demo events not yet present. Return how many were added and skipped."""
    events = EventRepository(session)
    used = events.codes_in_use([demo.code for demo in DEMO_EVENTS])
    missing = [demo for demo in DEMO_EVENTS if demo.code not in used]
    for demo in missing:
        events.add(**_details(demo, today).columns())
    session.commit()
    return len(missing), len(DEMO_EVENTS) - len(missing)


def _details(demo: DemoEvent, today: date) -> EventCreate:
    """Checked by the same rules as an event an administrator submits."""
    day = today + timedelta(days=demo.days_ahead)
    return EventCreate(
        code=demo.code,
        name=demo.name,
        venue=demo.venue,
        category=demo.category,
        starts_at=datetime.combine(day, time.fromisoformat(demo.time), INDIA),
        price=demo.price,
        seats_available=demo.seats,
    )


def main() -> None:
    factory = create_session_factory(Settings().database_url.get_secret_value())
    try:
        with factory() as session:
            added, skipped = seed_demo_events(session, datetime.now(INDIA).date())
    finally:
        factory.kw["bind"].dispose()
    print(f"Added {added} demo events; skipped {skipped} that already existed.")


if __name__ == "__main__":
    main()
