"""Administrators may name their own categories."""

import pytest

from tests.integration.event_factory import event_body, in_days


def create(client, headers, **overrides):
    return client.post("/api/events", headers=headers, json=event_body(**overrides))


def test_an_admin_can_use_a_new_category(client, admin):
    response = create(client, admin, category="  Stand-Up   Comedy ")

    assert response.status_code == 201
    assert response.json()["category"] == "stand-up comedy"


def test_search_finds_a_category_however_it_is_typed(client, admin):
    create(client, admin, category="Food Festival")

    found = client.get("/api/events/search", headers=admin, params={"category": " FOOD  festival"}).json()

    assert [event["category"] for event in found] == ["food festival"]


@pytest.mark.parametrize("category", ["", "   ", "x" * 31, "bad\x00name", 5, None], ids=repr)
def test_a_category_must_be_a_short_piece_of_text(client, admin, category):
    assert create(client, admin, category=category).status_code == 422


def test_lists_the_categories_of_upcoming_events(client, member, store_event):
    store_event(code="A", category="theatre")
    store_event(code="B", category="comedy")
    store_event(code="C", category="comedy")
    store_event(code="D", category="past-only", starts_at=in_days(-1))
    store_event(code="E", category="removed", deleted_at=in_days(-1))

    response = client.get("/api/events/categories", headers=member)

    assert response.status_code == 200
    assert response.json() == ["comedy", "theatre"]


def test_listing_categories_requires_login(client):
    assert client.get("/api/events/categories").status_code == 401
