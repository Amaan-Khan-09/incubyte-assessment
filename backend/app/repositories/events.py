"""Storage and lookup of events. Deleted events are invisible to every query."""

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Event
from app.schemas.events import EventSearch


class DuplicateEventCode(Exception):
    """Another event, current or deleted, already uses this code."""


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, **details) -> Event:
        """Insert an event. The caller commits."""
        event = Event(**details)
        self._session.add(event)
        self.save()
        self._session.refresh(event)
        return event

    def save(self) -> None:
        """Send pending changes, letting the database decide code uniqueness."""
        try:
            self._session.flush()
        except IntegrityError as error:
            self._session.rollback()
            if error.orig.diag.constraint_name == "uq_events_code":
                raise DuplicateEventCode from error
            raise

    def get(self, event_id: int, *, for_update: bool = False) -> Event | None:
        """Find a live event, optionally locking its row until commit."""
        query = select(Event).where(Event.id == event_id, Event.deleted_at.is_(None))
        if for_update:
            query = query.with_for_update()
        return self._session.scalar(query)

    def upcoming_categories(self, now: datetime) -> list[str]:
        """The categories of events that have not started at `now`, A to Z."""
        query = (
            select(Event.category)
            .where(Event.deleted_at.is_(None), Event.starts_at > now)
            .distinct()
            .order_by(Event.category)
        )
        return list(self._session.scalars(query))

    def codes_in_use(self, codes: list[str]) -> set[str]:
        """Which of these codes belong to an event, deleted ones included."""
        return set(self._session.scalars(select(Event.code).where(Event.code.in_(codes))))

    def add_seats(self, event_id: int, seats: int, limit: int, now: datetime) -> Event | None:
        """Increase seats in one statement, so concurrent changes cannot be lost.

        Returns None if there is no live event, it has started at `now`, or the
        total would pass `limit`.
        """
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.deleted_at.is_(None),
                Event.starts_at > now,
                Event.seats_available <= limit - seats,
            )
            .values(seats_available=Event.seats_available + seats)
            .returning(Event)
        )
        return self._session.scalar(statement)

    def take_seats(self, event_id: int, seats: int, now: datetime) -> Event | None:
        """Reduce seats in one statement, so concurrent bookings cannot oversell.

        Returns None, changing nothing, if there is no live event, it has started
        at `now`, or it has fewer than `seats` left.
        """
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.deleted_at.is_(None),
                Event.starts_at > now,
                Event.seats_available >= seats,
            )
            .values(seats_available=Event.seats_available - seats)
            .returning(Event)
        )
        return self._session.scalar(statement)

    def return_seats(self, event_id: int, seats: int, now: datetime) -> bool:
        """Give back booked seats, unless the event has started at `now`."""
        statement = (
            update(Event)
            .where(Event.id == event_id, Event.starts_at > now)
            .values(seats_available=Event.seats_available + seats)
            .returning(Event.id)
        )
        return self._session.scalar(statement) is not None

    def find_upcoming(self, now: datetime, filters: EventSearch | None = None) -> list[Event]:
        """Events that have not started at `now` and match, soonest first."""
        query = (
            select(Event)
            .where(Event.deleted_at.is_(None), Event.starts_at > now, *_conditions(filters or EventSearch()))
            .order_by(Event.starts_at, Event.id)
        )
        return list(self._session.scalars(query))


def _conditions(filters: EventSearch) -> list:
    """Translate the given filters into WHERE clauses."""
    conditions = []
    # autoescape makes %, _ and \\ in the search text match only themselves.
    if filters.name:
        conditions.append(Event.name.icontains(filters.name, autoescape=True))
    if filters.venue:
        conditions.append(Event.venue.icontains(filters.venue, autoescape=True))
    if filters.category:
        conditions.append(Event.category == filters.category)
    if filters.date_from:
        conditions.append(Event.starts_at >= filters.date_from)
    if filters.date_to:
        conditions.append(Event.starts_at <= filters.date_to)
    if filters.min_price is not None:
        conditions.append(Event.price_paise >= int(filters.min_price * 100))
    if filters.max_price is not None:
        conditions.append(Event.price_paise <= int(filters.max_price * 100))
    return conditions
