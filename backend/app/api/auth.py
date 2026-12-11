"""Registration and login routes."""

from datetime import timedelta

from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import AuthServiceDependency, SettingsDependency
from app.repositories.users import DuplicateEmail
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.security.tokens import create_access_token
from app.services.auth import InvalidCredentials

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, auth: AuthServiceDependency):
    try:
        return auth.register(body.email, body.password)
    except DuplicateEmail:
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.") from None


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, auth: AuthServiceDependency, settings: SettingsDependency):
    try:
        user = auth.authenticate(body.email, body.password)
    except InvalidCredentials:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    token = create_access_token(
        user.id,
        settings.jwt_secret.get_secret_value(),
        timedelta(minutes=settings.access_token_minutes),
    )
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))
