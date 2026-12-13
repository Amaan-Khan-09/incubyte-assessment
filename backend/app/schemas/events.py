"""Bodies of the event endpoints."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

from app.models import CATEGORY_MAX_LENGTH, Event

MAX_SEATS = 1_000_000
MAX_PRICE_RUPEES = 10_000_000
# Far beyond any real event, and well clear of the limits of date handling.
LATEST_START = datetime(2100, 12, 31, 23, 59, 59, tzinfo=UTC)

# PostgreSQL cannot store the NUL character.
NO_NUL = r"^[^\x00]*$"

EventCode = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=32, pattern=NO_NUL)
]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200, pattern=NO_NUL)]
# Any short name, written one way so that "Comedy " and "comedy" are the same.
Category = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, min_length=1, max_length=CATEGORY_MAX_LENGTH, pattern=NO_NUL
    ),
    AfterValidator(lambda value: " ".join(value.split())),
]
Price = Annotated[Decimal, Field(ge=0, le=MAX_PRICE_RUPEES, decimal_places=2)]


class EventDetails(BaseModel):
    """What an admin may set and later change."""

    model_config = ConfigDict(extra="forbid")

    code: EventCode
    name: Title
    venue: Title
    category: Category
    starts_at: Annotated[AwareDatetime, Field(le=LATEST_START)]
    price: Price

    def columns(self) -> dict:
        """The matching table columns, with the price in whole paise."""
        values = self.model_dump(exclude={"price"})
        values["price_paise"] = int(self.price * 100)
        return values


class EventCreate(EventDetails):
    seats_available: int = Field(strict=True, ge=0, le=MAX_SEATS)


class EventResponse(BaseModel):
    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: AwareDatetime
    price: float
    seats_available: int

    @classmethod
    def of(cls, event: Event) -> "EventResponse":
        return cls(
            id=event.id,
            code=event.code,
            name=event.name,
            venue=event.venue,
            category=event.category,
            starts_at=event.starts_at.astimezone(UTC),
            price=event.price_paise / 100,
            seats_available=event.seats_available,
        )


SearchText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200, pattern=NO_NUL)]


class EventSearch(BaseModel):
    """Optional filters, combined with AND. Both ends of a range are included."""

    name: SearchText | None = None
    venue: SearchText | None = None
    category: Category | None = None
    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None
    min_price: Price | None = None
    max_price: Price | None = None


class SeatAddition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seats: int = Field(strict=True, ge=1, le=MAX_SEATS)
