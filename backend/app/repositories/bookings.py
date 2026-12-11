"""Storage and lookup of bookings."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking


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

    def list_for_user(self, user_id: int) -> list[Booking]:
        """A user's bookings with their events, newest first."""
        query = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self._session.scalars(query))
