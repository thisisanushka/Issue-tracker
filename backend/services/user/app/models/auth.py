"""Data models for authentication: requests, responses, and domain objects."""

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, EmailStr, Field

if TYPE_CHECKING:
    from app.db.schemas.user import User


@dataclass(frozen=True, slots=True)
class SessionTokens:
    """Lightweight typed container for issued session tokens.

    Includes both JWT values and refresh token expiration metadata.
    """

    access_token: str
    refresh_token: str
    refresh_expires_at: datetime

    def __getitem__(self, key: str):
        """Provide dict-style access for backward-compatible route code."""
        try:
            return getattr(self, key)
        except AttributeError as exc:
            raise KeyError(key) from exc


@dataclass(frozen=True, slots=True)
class AuthResult:
    """Authenticated user and issued session tokens."""

    user: "User"
    tokens: SessionTokens


@dataclass(frozen=True, slots=True)
class GoogleLoginContext:
    """Authorization URL and anti-forgery values for the login redirect."""

    authorization_url: str
    state: str
    nonce: str


class SignUpRequest(BaseModel):
    """Request body for email-based user registration.

    Contains user credentials and profile data required to create
    a new account using email and password.
    """

    email: EmailStr
    password: str
    username: str


class SignInRequest(BaseModel):
    """Request body for email-based user authentication.

    Used to verify user credentials and issue authentication tokens.
    """

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Response model representing authenticated user details.

    Returned after successful signup or signin. Does not include
    sensitive fields like password.
    """

    id: str
    email: str
    username: str


class ForgotPasswordRequest(BaseModel):
    """Request body for initiating a password reset flow."""

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Request body for completing a password reset."""

    token: str
    new_password: str = Field(min_length=8)
