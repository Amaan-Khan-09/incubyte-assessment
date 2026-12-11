"""Event management rules."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Event
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate


class EventNotInFuture(Exception):
    """A new or changed start time has already passed."""


class EventService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._events = EventRepository(session)

    def create(self, details: EventCreate) -> Event:
        """Add an event, or raise EventNotInFuture or DuplicateEventCode."""
        self._require_future(details.starts_at)
        event = self._events.add(**details.columns())
        self._session.commit()
        return event

    @staticmethod
    def _require_future(starts_at: datetime) -> None:
        # An event has started at its exact start time.
        if starts_at <= datetime.now(UTC):
            raise EventNotInFuture
