"""Event details for tests."""

from datetime import UTC, datetime, timedelta


def in_days(days: float) -> datetime:
    return datetime.now(UTC) + timedelta(days=days)


def event_details(**overrides) -> dict:
    """Column values for a stored event."""
    return {
        "code": "ROCK1",
        "name": "Rock Night",
        "venue": "Town Hall",
        "category": "concert",
        "starts_at": in_days(30),
        "price_paise": 49950,
        "seats_available": 100,
        **overrides,
    }


def event_body(**overrides) -> dict:
    """A request body for creating an event."""
    return {
        "code": "ROCK1",
        "name": "Rock Night",
        "venue": "Town Hall",
        "category": "concert",
        "starts_at": in_days(30).isoformat(),
        "price": 499.50,
        "seats_available": 100,
        **overrides,
    }
