"""Event routes. All require login; changing events requires an admin."""

from fastapi import APIRouter, status

from app.api.dependencies import AdminUser, EventServiceDependency
from app.schemas.events import EventCreate, EventResponse

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(body: EventCreate, _: AdminUser, events: EventServiceDependency):
    return EventResponse.of(events.create(body))
