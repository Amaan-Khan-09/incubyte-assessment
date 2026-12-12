"""Error responses shared by all routes."""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.repositories.events import DuplicateEventCode
from app.services.bookings import (
    AlreadyCancelled,
    BookingNotFound,
    CancellationClosed,
    EventStarted,
    NotEnoughSeats,
    NotYourBooking,
)
from app.services.events import (
    EventClosed,
    EventHasBookings,
    EventNotFound,
    EventNotInFuture,
    InvalidDateRange,
    InvalidPriceRange,
    SeatLimitExceeded,
)


def validation_error_without_input(_: Request, error: RequestValidationError) -> JSONResponse:
    """FastAPI's usual 422, minus the submitted values, which may be passwords."""
    details = [{key: item[key] for key in ("type", "loc", "msg")} for item in error.errors()]
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(details)})


# Broken business rules, each with the status and sentence the client receives.
RULE_ERRORS: dict[type[Exception], tuple[int, str]] = {
    EventNotFound: (404, "Event not found."),
    EventClosed: (409, "This event has already started and can no longer be changed."),
    EventHasBookings: (409, "This event has confirmed bookings, so it cannot be deleted."),
    SeatLimitExceeded: (422, "An event cannot have more than 1,000,000 seats."),
    DuplicateEventCode: (409, "An event with this code already exists."),
    EventNotInFuture: (422, "The event must start in the future."),
    InvalidPriceRange: (422, "The minimum price is higher than the maximum price."),
    InvalidDateRange: (422, "The start date is after the end date."),
    EventStarted: (409, "This event has already started."),
    BookingNotFound: (404, "Booking not found."),
    NotYourBooking: (403, "You can only cancel your own bookings."),
    AlreadyCancelled: (409, "This booking is already cancelled."),
    CancellationClosed: (409, "This event has already started, so the booking cannot be cancelled."),
}


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, validation_error_without_input)
    for error_type, (status_code, message) in RULE_ERRORS.items():
        app.add_exception_handler(error_type, _responder(status_code, message))
    app.add_exception_handler(NotEnoughSeats, not_enough_seats)


def not_enough_seats(_: Request, error: NotEnoughSeats) -> JSONResponse:
    """Says how many seats are left, so the person can ask for fewer."""
    if error.seats_left == 0:
        message = "This event is sold out."
    elif error.seats_left == 1:
        message = "Only 1 seat is left."
    else:
        message = f"Only {error.seats_left} seats are left."
    return JSONResponse(status_code=409, content={"detail": message})


def _responder(status_code: int, message: str):
    def respond(_: Request, __: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": message})

    return respond
