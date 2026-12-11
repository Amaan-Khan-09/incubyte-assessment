"""Requests and database reads shared by the booking tests."""

from sqlalchemy import text


def book(client, headers, event_id, body):
    return client.post(f"/api/events/{event_id}/book", headers=headers, json=body)


def my_bookings(client, headers):
    return client.get("/api/bookings/me", headers=headers)


def seats_left(db_session, event_id) -> int:
    db_session.rollback()
    return db_session.scalar(text("SELECT seats_available FROM events WHERE id = :id"), {"id": event_id})


def booking_count(db_session, status: str = "confirmed") -> int:
    db_session.rollback()
    return db_session.scalar(text("SELECT count(*) FROM bookings WHERE status = :status"), {"status": status})


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)
