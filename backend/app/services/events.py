"""Event management rules."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Event
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate, EventSearch


class EventNotInFuture(Exception):
    """A new or changed start time has already passed."""


class InvalidPriceRange(Exception):
    """The minimum price exceeds the maximum."""


class InvalidDateRange(Exception):
    """The range of dates ends before it begins."""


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

    def upcoming(self, filters: EventSearch | None = None) -> list[Event]:
        """Events not yet started, optionally filtered."""
        if filters:
            low, high = filters.min_price, filters.max_price
            if low is not None and high is not None and low > high:
                raise InvalidPriceRange
            if filters.date_from and filters.date_to and filters.date_from > filters.date_to:
                raise InvalidDateRange
        return self._events.find_upcoming(datetime.now(UTC), filters)

    @staticmethod
    def _require_future(starts_at: datetime) -> None:
        # An event has started at its exact start time.
        if starts_at <= datetime.now(UTC):
            raise EventNotInFuture
