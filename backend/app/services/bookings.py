"""Booking rules."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Booking, User, has_started
from app.repositories.bookings import BookingRepository
from app.repositories.events import EventRepository
from app.services.events import EventNotFound


class EventStarted(Exception):
    """Tickets cannot be booked once an event has started."""


class NotEnoughSeats(Exception):
    """More tickets were asked for than are left."""

    def __init__(self, seats_left: int) -> None:
        super().__init__(seats_left)
        self.seats_left = seats_left


class BookingNotFound(Exception):
    """No booking has this id."""


class NotYourBooking(Exception):
    """Only the person who made a booking may cancel it."""


class AlreadyCancelled(Exception):
    """A booking can be cancelled once."""


class CancellationClosed(Exception):
    """Bookings cannot be cancelled once the event has started."""


class BookingService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._bookings = BookingRepository(session)
        self._events = EventRepository(session)

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        """Take seats and record the booking, both or neither."""
        now = datetime.now(UTC)
        event = self._events.take_seats(event_id, tickets, now)
        if event is None:
            raise self._refusal(event_id, now)
        booking = self._bookings.add(
            user_id=user.id,
            event=event,
            tickets=tickets,
            total_price_paise=tickets * event.price_paise,
        )
        self._session.commit()
        return booking

    def cancel(self, user: User, booking_id: int) -> Booking:
        """Cancel a booking and return its seats, both or neither."""
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise BookingNotFound
        if booking.user_id != user.id:
            raise NotYourBooking
        if not self._bookings.mark_cancelled(booking_id):
            raise AlreadyCancelled
        if not self._events.return_seats(booking.event_id, booking.tickets, datetime.now(UTC)):
            self._session.rollback()
            raise CancellationClosed
        self._session.commit()
        return booking

    def mine(self, user: User) -> list[Booking]:
        return self._bookings.list_for_user(user.id)

    def _refusal(self, event_id: int, now: datetime) -> Exception:
        """Why seats could not be taken."""
        event = self._events.get(event_id)
        if event is None:
            return EventNotFound()
        if has_started(event.starts_at, now):
            return EventStarted()
        return NotEnoughSeats(event.seats_available)
