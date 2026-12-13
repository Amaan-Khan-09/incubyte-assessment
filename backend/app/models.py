"""Database tables."""

from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

ROLE_USER = "user"
ROLE_ADMIN = "admin"

CATEGORY_MAX_LENGTH = 30

BOOKING_CONFIRMED = "confirmed"
BOOKING_CANCELLED = "cancelled"


def has_started(starts_at: datetime, now: datetime) -> bool:
    """An event has started at its exact start time."""
    return starts_at <= now


class User(Base):
    """A person who can log in. `email` is stored trimmed and lowercased."""

    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('user', 'admin')", name="role"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(10), default=ROLE_USER)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Event(Base):
    """Something tickets can be booked for.

    Deleting an event sets `deleted_at`, which keeps booking history intact and
    keeps `code` reserved. `code` is stored trimmed and uppercased.
    """

    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("trim(category) <> ''", name="category"),
        CheckConstraint("price_paise >= 0", name="price_paise"),
        CheckConstraint("seats_available >= 0", name="seats_available"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    venue: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(CATEGORY_MAX_LENGTH))
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    price_paise: Mapped[int] = mapped_column(BigInteger)
    seats_available: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Booking(Base):
    """Tickets one user holds for one event.

    `total_price_paise` is fixed when booked, so later price changes do not affect it.
    """

    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets >= 1", name="tickets"),
        CheckConstraint("total_price_paise >= 0", name="total_price_paise"),
        CheckConstraint("status IN ('confirmed', 'cancelled')", name="status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    tickets: Mapped[int]
    total_price_paise: Mapped[int] = mapped_column(BigInteger)
    booked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(String(10), default=BOOKING_CONFIRMED)

    event: Mapped[Event] = relationship(lazy="joined")
