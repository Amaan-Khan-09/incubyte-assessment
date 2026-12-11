"""Event routes. All require login; changing events requires an admin."""

from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.dependencies import AdminUser, CurrentUser, EventServiceDependency
from app.schemas.events import EventCreate, EventResponse, EventSearch

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(body: EventCreate, _: AdminUser, events: EventServiceDependency):
    return EventResponse.of(events.create(body))


@router.get("", response_model=list[EventResponse])
def list_upcoming_events(_: CurrentUser, events: EventServiceDependency):
    return [EventResponse.of(event) for event in events.upcoming()]


@router.get("/search", response_model=list[EventResponse])
def search_events(filters: Annotated[EventSearch, Query()], _: CurrentUser, events: EventServiceDependency):
    return [EventResponse.of(event) for event in events.upcoming(filters)]
