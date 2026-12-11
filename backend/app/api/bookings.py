"""Booking routes. All require login."""

from fastapi import APIRouter, status

from app.api.dependencies import BookingServiceDependency, CurrentUser
from app.api.events import EventId
from app.schemas.bookings import BookingRequest, BookingResponse

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_tickets(event_id: EventId, body: BookingRequest, user: CurrentUser, bookings: BookingServiceDependency):
    return BookingResponse.of(bookings.book(user, event_id, body.tickets))


@router.get("/bookings/me", response_model=list[BookingResponse])
def list_my_bookings(user: CurrentUser, bookings: BookingServiceDependency):
    return [BookingResponse.of(booking) for booking in bookings.mine(user)]
