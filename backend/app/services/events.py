"""Event management rules."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Event
from app.repositories.bookings import BookingRepository
from app.repositories.events import EventRepository
from app.schemas.events import MAX_SEATS, EventCreate, EventDetails, EventSearch


class EventNotFound(Exception):
    """No live event has this id."""


class EventNotInFuture(Exception):
    """A new or changed start time has already passed."""


class EventClosed(Exception):
    """An event that has started can no longer be changed."""


class EventHasBookings(Exception):
    """An event with confirmed bookings cannot be deleted."""


class SeatLimitExceeded(Exception):
    """An event would have more seats than are allowed."""


class InvalidPriceRange(Exception):
    """The minimum price exceeds the maximum."""


class InvalidDateRange(Exception):
    """The range of dates ends before it begins."""


class EventService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._events = EventRepository(session)
        self._bookings = BookingRepository(session)

    def create(self, details: EventCreate) -> Event:
        """Add an event, or raise EventNotInFuture or DuplicateEventCode."""
        self._require_future(details.starts_at)
        event = self._events.add(**details.columns())
        self._session.commit()
        return event

    def update(self, event_id: int, details: EventDetails) -> Event:
        """Replace an event's details. Seats are changed only by adding them."""
        event = self._lock(event_id)
        if event.starts_at <= datetime.now(UTC):
            raise EventClosed
        if details.starts_at != event.starts_at:
            self._require_future(details.starts_at)
        for column, value in details.columns().items():
            setattr(event, column, value)
        self._events.save()
        self._session.commit()
        return event

    def delete(self, event_id: int) -> None:
        """Hide an event. Its history stays and its code stays reserved."""
        # The lock makes a booking in progress finish before bookings are checked.
        event = self._lock(event_id)
        if self._bookings.has_confirmed(event_id):
            raise EventHasBookings
        event.deleted_at = datetime.now(UTC)
        self._session.commit()

    def _lock(self, event_id: int) -> Event:
        """The live event, locked so concurrent changes wait their turn."""
        event = self._events.get(event_id, for_update=True)
        if event is None:
            raise EventNotFound
        return event

    def add_seats(self, event_id: int, seats: int) -> Event:
        now = datetime.now(UTC)
        event = self._events.add_seats(event_id, seats, MAX_SEATS, now)
        if event is None:
            current = self._events.get(event_id)
            if current is None:
                raise EventNotFound
            if current.starts_at <= now:
                raise EventClosed
            raise SeatLimitExceeded
        self._session.commit()
        return event

    def categories(self) -> list[str]:
        return self._events.upcoming_categories(datetime.now(UTC))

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
