"""Booking routes. All require login."""

from typing import Annotated

from fastapi import APIRouter, Path, status

from app.api.dependencies import BookingServiceDependency, CurrentUser
from app.api.events import EventId
from app.schemas.bookings import BookingRequest, BookingResponse

router = APIRouter(prefix="/api", tags=["bookings"])

# Bounded to what the id column can hold.
BookingId = Annotated[int, Path(ge=1, le=2**31 - 1)]


@router.post("/events/{event_id}/book", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_tickets(event_id: EventId, body: BookingRequest, user: CurrentUser, bookings: BookingServiceDependency):
    return BookingResponse.of(bookings.book(user, event_id, body.tickets))


@router.get("/bookings/me", response_model=list[BookingResponse])
def list_my_bookings(user: CurrentUser, bookings: BookingServiceDependency):
    return [BookingResponse.of(booking) for booking in bookings.mine(user)]


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(booking_id: BookingId, user: CurrentUser, bookings: BookingServiceDependency):
    return BookingResponse.of(bookings.cancel(user, booking_id))
