"""Storage and lookup of events. Deleted events are invisible to every query."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Event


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

    def find_upcoming(self, now: datetime) -> list[Event]:
        """Events that have not started at `now`, soonest first."""
        query = (
            select(Event)
            .where(Event.deleted_at.is_(None), Event.starts_at > now)
            .order_by(Event.starts_at, Event.id)
        )
        return list(self._session.scalars(query))
