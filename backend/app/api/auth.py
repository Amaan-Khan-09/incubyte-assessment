"""Registration and login routes."""

from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import AuthServiceDependency
from app.repositories.users import DuplicateEmail
from app.schemas.auth import RegisterRequest, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, auth: AuthServiceDependency):
    try:
        return auth.register(body.email, body.password)
    except DuplicateEmail:
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.") from None
