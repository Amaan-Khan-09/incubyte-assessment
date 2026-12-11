from tests.integration.booking_helpers import book, my_bookings


def test_lists_only_my_bookings_newest_first(client, headers_for, store_event):
    asha, ravi = headers_for("user"), headers_for("admin")
    first = store_event(code="FIRST", name="First")
    second = store_event(code="SECOND", name="Second")
    book(client, asha, first.id, {"tickets": 1})
    book(client, ravi, first.id, {"tickets": 4})
    book(client, asha, second.id, {"tickets": 2})

    response = my_bookings(client, asha)

    assert response.status_code == 200
    assert [(item["event"]["name"], item["tickets"]) for item in response.json()] == [("Second", 2), ("First", 1)]


def test_is_empty_before_any_booking(client, member):
    assert my_bookings(client, member).json() == []


def test_requires_login(client):
    assert my_bookings(client, {}).status_code == 401
