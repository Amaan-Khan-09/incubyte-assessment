"""Bodies of the booking endpoints."""

from datetime import UTC

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator
from pydantic_core import PydanticCustomError

from app.models import Booking


class BookingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # No event can hold more than this, and the database column cannot either.
    tickets: int = Field(le=2**31 - 1)

    @field_validator("tickets", mode="before")
    @classmethod
    def whole_number(cls, value: object) -> object:
        # bool is a subclass of int, so it is excluded explicitly.
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise PydanticCustomError("ticket_count", "Tickets must be a whole number of at least 1.")
        return value


class BookedEvent(BaseModel):
    """The parts of an event a booking is shown with."""

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: AwareDatetime


class BookingResponse(BaseModel):
    id: int
    tickets: int
    total_price: float
    booked_at: AwareDatetime
    status: str
    event: BookedEvent

    @classmethod
    def of(cls, booking: Booking) -> "BookingResponse":
        event = booking.event
        return cls(
            id=booking.id,
            tickets=booking.tickets,
            total_price=booking.total_price_paise / 100,
            booked_at=booking.booked_at.astimezone(UTC),
            status=booking.status,
            event=BookedEvent(
                id=event.id,
                code=event.code,
                name=event.name,
                venue=event.venue,
                category=event.category,
                starts_at=event.starts_at.astimezone(UTC),
            ),
        )
