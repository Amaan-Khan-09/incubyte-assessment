"""Event routes. All require login; changing events requires an admin."""

from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.api.dependencies import AdminUser, CurrentUser, EventServiceDependency
from app.schemas.events import EventCreate, EventDetails, EventResponse, EventSearch, SeatAddition

router = APIRouter(prefix="/api/events", tags=["events"])

# Bounded to what the id column can hold.
EventId = Annotated[int, Path(ge=1, le=2**31 - 1)]


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(body: EventCreate, _: AdminUser, events: EventServiceDependency):
    return EventResponse.of(events.create(body))


@router.get("", response_model=list[EventResponse])
def list_upcoming_events(_: CurrentUser, events: EventServiceDependency):
    return [EventResponse.of(event) for event in events.upcoming()]


@router.get("/search", response_model=list[EventResponse])
def search_events(filters: Annotated[EventSearch, Query()], _: CurrentUser, events: EventServiceDependency):
    return [EventResponse.of(event) for event in events.upcoming(filters)]


@router.get("/categories", response_model=list[str])
def list_categories(_: CurrentUser, events: EventServiceDependency):
    return events.categories()


@router.put("/{event_id}", response_model=EventResponse)
def update_event(event_id: EventId, body: EventDetails, _: AdminUser, events: EventServiceDependency):
    return EventResponse.of(events.update(event_id, body))


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: EventId, _: AdminUser, events: EventServiceDependency):
    events.delete(event_id)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats(event_id: EventId, body: SeatAddition, _: AdminUser, events: EventServiceDependency):
    return EventResponse.of(events.add_seats(event_id, body.seats))
