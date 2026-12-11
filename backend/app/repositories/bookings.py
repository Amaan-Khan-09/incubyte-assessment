"""Storage and lookup of bookings."""

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import BOOKING_CANCELLED, BOOKING_CONFIRMED, Booking


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, **details) -> Booking:
        """Insert a booking. The caller commits."""
        booking = Booking(**details)
        self._session.add(booking)
        self._session.flush()
        self._session.refresh(booking)
        return booking

    def get(self, booking_id: int) -> Booking | None:
        return self._session.get(Booking, booking_id)

    def has_confirmed(self, event_id: int) -> bool:
        query = select(Booking.id).where(Booking.event_id == event_id, Booking.status == BOOKING_CONFIRMED)
        return self._session.scalar(query.limit(1)) is not None

    def mark_cancelled(self, booking_id: int) -> bool:
        """Cancel a confirmed booking, in one statement so it happens only once."""
        statement = (
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == BOOKING_CONFIRMED)
            .values(status=BOOKING_CANCELLED)
            .returning(Booking.id)
        )
        return self._session.scalar(statement) is not None

    def list_for_user(self, user_id: int) -> list[Booking]:
        """A user's bookings with their events, newest first."""
        query = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self._session.scalars(query))
