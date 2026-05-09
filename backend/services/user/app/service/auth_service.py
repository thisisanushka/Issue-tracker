"""Auth application services for OAuth, JWT sessions, and credentials flows."""

import asyncio
import re
from datetime import timedelta
from typing import Any
from urllib.parse import urlencode
from uuid import UUID

from app.core.config import settings
from app.core.email_service import send_email
from app.core.logger import logger
from app.core.oauth import (
    OAuthError,
    build_google_authorization_url,
    exchange_code_for_tokens,
    verify_google_id_token,
)
from app.core.security import (
    cookie_max_age_seconds,
    create_token,
    generate_nonce,
    generate_state,
    hash_password,
    parse_token_cookie,
    refresh_token_fingerprint,
    verify_password,
)
from app.db.schemas.user import User
from app.models.auth import AuthResult, GoogleLoginContext, SessionTokens, UserResponse
from app.repo.password_reset_repo import (
    delete_reset_token,
    generate_reset_token,
    get_reset_token,
    save_reset_token,
)
from app.repo.redis_token_repo import (
    delete_refresh_token,
    get_refresh_token,
    save_refresh_token,
)
from app.repo.user_repo import (
    create_email_user,
    create_google_user,
    get_user_by_email,
    get_user_by_username,
    update_google_profile,
)
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

# ========================
# TOKEN HANDLING
# ========================


async def issue_session_tokens_from_claims(
    *,
    user_id: UUID,
    email: str,
    username: str | None = None,
) -> SessionTokens:
    """Issue access and refresh tokens from identity claims."""
    access_token, _, _ = create_token(
        subject=str(user_id),
        email=email,
        token_type="access",
        username=username,
    )
    refresh_token, refresh_jti, refresh_expires_at = create_token(
        subject=str(user_id),
        email=email,
        token_type="refresh",
        username=username,
    )

    fingerprint = refresh_token_fingerprint(refresh_token)
    ttl = timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    await save_refresh_token(
        fingerprint=fingerprint,
        jti=refresh_jti,
        user_id=str(user_id),
        email=email,
        username=username,
        ttl=ttl,
    )

    return SessionTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        refresh_expires_at=refresh_expires_at,
    )


async def issue_session_tokens(user: User) -> SessionTokens:
    """Issue tokens from User model."""
    return await issue_session_tokens_from_claims(
        user_id=user.id,
        email=user.email,
        username=user.username,
    )


async def rotate_refresh_token(refresh_token: str) -> tuple[UUID, SessionTokens]:
    """Rotate refresh token and enforce single use."""
    payload = parse_token_cookie(refresh_token, expected_type="refresh")
    fingerprint = refresh_token_fingerprint(refresh_token)

    stored = await get_refresh_token(fingerprint)
    if stored is None:
        raise ValueError("Refresh token is revoked or expired")

    await delete_refresh_token(fingerprint)

    tokens = await issue_session_tokens_from_claims(
        user_id=UUID(payload["sub"]),
        email=payload["email"],
        username=payload.get("username"),
    )

    return UUID(payload["sub"]), tokens


async def revoke_refresh_token_from_cookie(refresh_token: str | None) -> None:
    """Revoke refresh token safely."""
    if not refresh_token:
        return

    try:
        parse_token_cookie(refresh_token, expected_type="refresh")
    except Exception:  # noqa: BLE001
        return

    fingerprint = refresh_token_fingerprint(refresh_token)
    await delete_refresh_token(fingerprint)


# ========================
# GOOGLE AUTH
# ========================


def prepare_google_login() -> GoogleLoginContext:
    """Prepare Google OAuth redirect."""
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth credentials are not configured",
        )

    state = generate_state()
    nonce = generate_nonce()
    return GoogleLoginContext(
        authorization_url=build_google_authorization_url(state=state, nonce=nonce),
        state=state,
        nonce=nonce,
    )


async def resolve_google_claims(
    *,
    code: str | None,
    state: str | None,
    expected_state: str | None,
    nonce: str | None,
) -> dict[str, Any]:
    """Validate callback parameters and return verified Google claims."""
    if not code or not state or not expected_state or not nonce:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing OAuth callback parameters",
        )

    if state != expected_state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth state validation failed",
        )

    try:
        token_data = await exchange_code_for_tokens(code)
        id_token = token_data.get("id_token")

        if not id_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Google token response missing id_token",
            )

        return verify_google_id_token(id_token, nonce=nonce)
    except OAuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


async def authenticate_google_callback(
    db: AsyncSession,
    *,
    code: str | None,
    state: str | None,
    expected_state: str | None,
    nonce: str | None,
) -> AuthResult:
    """Handle Google callback."""
    try:
        claims = await resolve_google_claims(
            code=code,
            state=state,
            expected_state=expected_state,
            nonce=nonce,
        )

        email = claims["email"].lower()
        google_sub = claims["sub"]
        avatar = claims.get("picture")

        user = await get_user_by_email(db, email)
        if user is None:
            username = email.split("@")[0]
            user = await create_google_user(
                db,
                email=email,
                google_sub=google_sub,
                username=username,
                avatar=avatar,
            )
        else:
            user = await update_google_profile(
                db,
                user=user,
                google_sub=google_sub,
                avatar=avatar,
            )

        tokens = await issue_session_tokens(user)
        await db.commit()
        return AuthResult(user=user, tokens=tokens)

    except Exception:
        await db.rollback()
        raise


# ========================
# USER AUTH
# ========================


def _normalize_username_seed(seed: str) -> str:
    """Normalize username."""
    normalized = re.sub(r"[^a-z0-9]+", "", seed.lower())
    return normalized[:24] if normalized else "user"


async def signup_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
    username: str,
) -> AuthResult:
    """Signup user."""
    email = email.lower()
    if await get_user_by_email(db, email):
        raise HTTPException(status_code=400, detail="Email already registered")

    username = _normalize_username_seed(username)
    if await get_user_by_username(db, username):
        raise HTTPException(status_code=400, detail="Username already taken")

    user = await create_email_user(
        db,
        email=email,
        password_hash=hash_password(password),
        username=username,
    )

    tokens = await issue_session_tokens(user)
    await db.commit()
    return AuthResult(user=user, tokens=tokens)


async def signin_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
) -> AuthResult:
    """Signin user."""
    user = await get_user_by_email(db, email.lower())

    if not user or not user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    tokens = await issue_session_tokens(user)
    await db.commit()
    return AuthResult(user=user, tokens=tokens)


async def refresh_user_session(refresh_token: str | None) -> SessionTokens:
    """Refresh session using redis-based rotation."""
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
        )

    try:
        _, tokens = await rotate_refresh_token(refresh_token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    return tokens


# ========================
# RESPONSE HELPERS
# ========================


def set_auth_cookies(response: Any, *, access_token: str, refresh_token: str) -> None:
    """Set auth cookies."""
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=cookie_max_age_seconds("access"),
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=cookie_max_age_seconds("refresh"),
        path="/api/v1/auth",
    )


def clear_auth_cookies(response: Any) -> None:
    """Clear cookies."""
    response.delete_cookie("access_token", path="/", domain=settings.COOKIE_DOMAIN)
    response.delete_cookie(
        "refresh_token", path="/api/v1/auth", domain=settings.COOKIE_DOMAIN
    )


def build_user_response(user: User) -> UserResponse:
    """Build user response."""
    return UserResponse(id=str(user.id), email=user.email, username=user.username)


def error_redirect_url(message: str) -> str:
    """Build error redirect URL."""
    query = urlencode({"error": message})
    return f"{settings.FRONTEND_ERROR_REDIRECT_URL}?{query}"


# ========================
# PASSWORD RESET
# ========================


def _build_reset_email_html(
    *,
    reset_url: str,
    username: str,
) -> str:
    """Build the HTML body for a password reset email."""
    expire_label = f"{settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Reset your password</title>
</head>
<body>
  <p>Hello {username},</p>

  <p>
    Click below to reset your password:
  </p>

  <p>
    <a href="{reset_url}">
      Reset Password
    </a>
  </p>

  <p>
    This link expires in {expire_label}.
  </p>
</body>
</html>"""


async def request_password_reset(
    db: AsyncSession,
    *,
    email: str,
) -> None:
    """Initiate a password reset email flow."""
    user = await get_user_by_email(
        db,
        email.lower(),
    )

    if user is None:
        return

    token = generate_reset_token()

    ttl = timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES)

    await save_reset_token(
        token=token,
        user_id=str(user.id),
        email=user.email,
        ttl=ttl,
    )

    reset_url = f"{settings.FRONTEND_RESET_PASSWORD_URL}?token={token}"

    html = _build_reset_email_html(
        reset_url=reset_url,
        username=user.username,
    )

    try:
        await asyncio.to_thread(
            send_email,
            to_email=user.email,
            subject="Reset your password",
            body=html,
            is_html=True,
        )

    except Exception:
        logger.error(
            "Failed to deliver password reset email to {}",
            user.email,
        )


async def complete_password_reset(
    db: AsyncSession,
    *,
    token: str,
    new_password: str,
) -> None:
    """Validate token and update password."""
    stored = await get_reset_token(token)

    if stored is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token is invalid or has expired",
        )

    user = await get_user_by_email(
        db,
        stored["email"],
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token is invalid or has expired",
        )

    await delete_reset_token(token)

    user.password = hash_password(new_password)

    await db.flush()
    await db.commit()
