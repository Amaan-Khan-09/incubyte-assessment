"""Bodies of the authentication endpoints."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# The upper bound stops very large inputs from tying up the password hasher.
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)


class LoginRequest(BaseModel):
    """No format rules here, so a failed login reveals nothing about accounts."""

    # PostgreSQL cannot store or compare the NUL character.
    email: str = Field(max_length=320, pattern=r"^[^\x00]*$")
    password: str = Field(max_length=MAX_PASSWORD_LENGTH)


class UserResponse(BaseModel):
    """A user as clients see one: never the password hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
