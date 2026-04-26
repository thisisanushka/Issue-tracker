"""Authentication routes for Google OAuth and JWT cookie sessions.

This module handles login redirects, callback processing, token refresh,
logout, and lightweight identity endpoints.
"""

from typing import Annotated, Any
from urllib.parse import urlencode

from app.core.config import settings
from app.core.oauth import (
    OAuthError,
    build_google_authorization_url,
    exchange_code_for_tokens,
    verify_google_id_token,
)
from app.core.security import (
    build_jwks,
    cookie_max_age_seconds,
    generate_nonce,
    generate_state,
    hash_password,
    parse_token_cookie,
    verify_password,
)
from app.db.conn import get_db
from app.repo.user_repo import (
    create_email_user,
    create_google_user,
    get_user_by_email,
    update_google_profile,
)
from app.service.auth_service import (
    issue_session_tokens,
    revoke_refresh_token_from_cookie,
    rotate_refresh_token,
)
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["Auth"])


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
    role: str


DbSession = Annotated[AsyncSession, Depends(get_db)]


def _set_auth_cookies(
    response: Response, *, access_token: str, refresh_token: str
) -> None:
    """Attach access and refresh tokens as HTTP-only cookies.

    Cookie attributes are read from settings to enforce environment-specific
    security and domain behavior.
    """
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


def _clear_auth_cookies(response: Response) -> None:
    """Remove authentication cookies from the response.

    Paths and domain mirror cookie creation to ensure browsers clear values
    reliably.
    """
    response.delete_cookie(
        key="access_token",
        domain=settings.COOKIE_DOMAIN,
        path="/",
    )
    response.delete_cookie(
        key="refresh_token",
        domain=settings.COOKIE_DOMAIN,
        path="/api/v1/auth",
    )


def _error_redirect(message: str) -> RedirectResponse:
    """Redirect the user to the frontend error page with a message.

    The message is URL-encoded to safely pass user-readable details.
    """
    query = urlencode({"error": message})
    url = f"{settings.FRONTEND_ERROR_REDIRECT_URL}?{query}"
    return RedirectResponse(url=url, status_code=status.HTTP_303_SEE_OTHER)


async def resolve_google_claims(
    *,
    request: Request,
    code: str | None,
    state: str | None,
) -> dict[str, Any]:
    """Validate callback parameters and return verified Google claims.

    This performs state and nonce checks, exchanges the code, and validates
    the returned ID token.
    """
    expected_state = request.cookies.get("oauth_state")
    nonce = request.cookies.get("oauth_nonce")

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


@router.get("/google/login")
async def google_login() -> RedirectResponse:
    """Start Google OAuth by redirecting to the authorization page.

    A short-lived state and nonce are stored in cookies to protect the
    callback from CSRF and replay attacks.
    """
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth credentials are not configured",
        )

    state = generate_state()
    nonce = generate_nonce()
    auth_url = build_google_authorization_url(state=state, nonce=nonce)

    redirect = RedirectResponse(url=auth_url, status_code=status.HTTP_303_SEE_OTHER)
    redirect.set_cookie(
        key="oauth_state",
        value=state,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=600,
        domain=settings.COOKIE_DOMAIN,
        path="/",
    )
    redirect.set_cookie(
        key="oauth_nonce",
        value=nonce,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=600,
        domain=settings.COOKIE_DOMAIN,
        path="/",
    )
    return redirect


@router.get("/google/callback")
async def google_callback(
    request: Request,
    db: DbSession,
    code: str | None = None,
    state: str | None = None,
) -> RedirectResponse:
    """Handle Google callback and create or update a local session.

    After claim verification, the user record is upserted, JWT cookies are
    issued, and the browser is redirected to the frontend.
    """
    try:
        google_claims = await resolve_google_claims(
            request=request,
            code=code,
            state=state,
        )
        email = google_claims["email"].lower()
        google_sub = google_claims["sub"]
        avatar = google_claims.get("picture")
        user = await get_user_by_email(db, email)

        if user is None:
            username = google_claims.get("name") or email.split("@")[0]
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

        tokens = await issue_session_tokens(db, user)
        await db.commit()

        redirect = RedirectResponse(
            url=settings.FRONTEND_SUCCESS_REDIRECT_URL,
            status_code=status.HTTP_303_SEE_OTHER,
        )
        _set_auth_cookies(
            redirect,
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
        )
        redirect.delete_cookie("oauth_state", path="/", domain=settings.COOKIE_DOMAIN)
        redirect.delete_cookie("oauth_nonce", path="/", domain=settings.COOKIE_DOMAIN)
        return redirect
    except (OAuthError, ValueError) as exc:
        await db.rollback()
        return _error_redirect(str(exc))


@router.post("/refresh")
async def refresh_access_token(
    request: Request,
    db: DbSession,
) -> JSONResponse:
    """Rotate the refresh token and issue a fresh token pair.

    The old refresh token is revoked in storage before new cookies are sent,
    reducing replay risk.
    """
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
        )

    try:
        _, tokens = await rotate_refresh_token(db, refresh_token)
        await db.commit()
    except ValueError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    response = JSONResponse({"message": "Token refreshed"})
    _set_auth_cookies(
        response,
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
    )
    return response


@router.post("/logout")
async def logout(
    request: Request,
    db: DbSession,
) -> JSONResponse:
    """Revoke the current refresh token and clear auth cookies

    This endpoint is safe to call even when cookies are missing or already
    invalid.
    """
    refresh_token = request.cookies.get("refresh_token")
    await revoke_refresh_token_from_cookie(db, refresh_token)
    await db.commit()

    response = JSONResponse({"message": "Logged out"})
    _clear_auth_cookies(response)
    response.delete_cookie("oauth_state", path="/", domain=settings.COOKIE_DOMAIN)
    response.delete_cookie("oauth_nonce", path="/", domain=settings.COOKIE_DOMAIN)
    return response


@router.get("/me")
async def me(request: Request) -> dict[str, Any]:
    """Return basic identity claims from the access token cookie.

    The endpoint validates token signature and type before exposing selected
    claims.
    """
    access_token = request.cookies.get("access_token")
    payload = parse_token_cookie(access_token, expected_type="access")
    return {
        "id": payload.get("sub"),
        "email": payload.get("email"),
        "role": payload.get("role"),
    }


@router.get("/jwks")
async def jwks() -> dict[str, Any]:
    """Expose the public JSON Web Key Set for JWT verification.

    External services can use this key set to verify tokens issued by this
    service.
    """
    return build_jwks()


@router.post("/signup", response_model=UserResponse, status_code=201)
async def signup(body: SignUpRequest, response: Response, db: DbSession):
    """Register a new user using email and password.

    Validates input, ensures the email is not already registered,
    hashes the password, creates the user in the database, and
    issues authentication tokens via cookies.
    """
    existing = await get_user_by_email(db, body.email.lower())
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    password_hash = hash_password(body.password)

    user = await create_email_user(
        db,
        email=body.email.lower(),
        password_hash=password_hash,
        username=body.username,
    )

    tokens = await issue_session_tokens(db, user)
    await db.commit()

    _set_auth_cookies(
        response,
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
    )

    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        role=user.role.value,
    )


@router.post("/signin", response_model=UserResponse)
async def signin(body: SignInRequest, response: Response, db: DbSession):
    """Authenticate user using email and password.

    Verifies credentials against stored user data and issues
    access and refresh tokens via cookies upon successful login.
    """
    user = await get_user_by_email(db, body.email.lower())

    if not user or not user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(body.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    tokens = await issue_session_tokens(db, user)
    await db.commit()

    _set_auth_cookies(
        response,
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
    )

    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        role=user.role.value,
    )
