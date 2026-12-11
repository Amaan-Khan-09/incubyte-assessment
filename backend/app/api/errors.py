"""Error responses shared by all routes."""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.repositories.events import DuplicateEventCode
from app.services.events import (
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
    SeatLimitExceeded: (422, "An event cannot have more than 1,000,000 seats."),
    DuplicateEventCode: (409, "An event with this code already exists."),
    EventNotInFuture: (422, "The event must start in the future."),
    InvalidPriceRange: (422, "The minimum price is higher than the maximum price."),
    InvalidDateRange: (422, "The start date is after the end date."),
}


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, validation_error_without_input)
    for error_type, (status_code, message) in RULE_ERRORS.items():
        app.add_exception_handler(error_type, _responder(status_code, message))


def _responder(status_code: int, message: str):
    def respond(_: Request, __: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": message})

    return respond
