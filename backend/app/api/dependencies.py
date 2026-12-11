"""Objects that routes ask FastAPI to provide."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import Settings
from app.models import ROLE_ADMIN, User
from app.repositories.users import UserRepository
from app.security.tokens import InvalidToken, read_access_token
from app.services.auth import AuthService
from app.services.bookings import BookingService
from app.services.events import EventService


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


SettingsDependency = Annotated[Settings, Depends(get_settings)]


def get_session(request: Request) -> Iterator[Session]:
    """One database session per request; uncommitted work is rolled back."""
    with request.app.state.session_factory() as session:
        yield session


SessionDependency = Annotated[Session, Depends(get_session)]


def get_auth_service(session: SessionDependency) -> AuthService:
    return AuthService(session)


AuthServiceDependency = Annotated[AuthService, Depends(get_auth_service)]


def get_event_service(session: SessionDependency) -> EventService:
    return EventService(session)


EventServiceDependency = Annotated[EventService, Depends(get_event_service)]

def get_booking_service(session: SessionDependency) -> BookingService:
    return BookingService(session)


BookingServiceDependency = Annotated[BookingService, Depends(get_booking_service)]

# auto_error=False so that every failure gets the same 401 below.
_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: SessionDependency,
    settings: SettingsDependency,
) -> User:
    """The account named by the request's token, as stored now."""
    unauthorised = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Please log in.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorised
    try:
        user_id = read_access_token(credentials.credentials, settings.jwt_secret.get_secret_value())
    except InvalidToken:
        raise unauthorised from None
    user = UserRepository(session).get(user_id)
    if user is None:
        raise unauthorised
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> User:
    if user.role != ROLE_ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator access is required.")
    return user


AdminUser = Annotated[User, Depends(require_admin)]
