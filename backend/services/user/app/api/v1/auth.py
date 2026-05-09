"""Authentication routes for Google OAuth and JWT cookie sessions."""

from typing import Annotated, Any

from app.core.config import settings
from app.core.security import build_jwks
from app.db.conn import get_db
from app.models.auth import (
    ForgotPasswordRequest,
    ResetPasswordRequest,
    SignInRequest,
    SignUpRequest,
    UserResponse,
)
from app.service.auth_service import (
    authenticate_google_callback,
    build_user_response,
    clear_auth_cookies,
    complete_password_reset,
    error_redirect_url,
    prepare_google_login,
    refresh_user_session,
    request_password_reset,
    revoke_refresh_token_from_cookie,
    set_auth_cookies,
    signin_user,
    signup_user,
)
from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/auth", tags=["Auth"])
DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("/google/login")
async def google_login() -> RedirectResponse:
    """Start Google OAuth by redirecting to the authorization page."""

    login_context = prepare_google_login()

    redirect = RedirectResponse(
        url=login_context.authorization_url,
        status_code=status.HTTP_303_SEE_OTHER,
    )
    redirect.set_cookie(
        key="oauth_state",
        value=login_context.state,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=600,
        domain=settings.COOKIE_DOMAIN,
        path="/",
    )
    redirect.set_cookie(
        key="oauth_nonce",
        value=login_context.nonce,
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
    """Handle Google callback and create or update a local session."""

    try:
        auth_result = await authenticate_google_callback(
            db,
            code=code,
            state=state,
            expected_state=request.cookies.get("oauth_state"),
            nonce=request.cookies.get("oauth_nonce"),
        )
    except Exception as exc:
        return RedirectResponse(
            url=error_redirect_url(str(exc)),
            status_code=status.HTTP_303_SEE_OTHER,
        )

    redirect = RedirectResponse(
        url=settings.FRONTEND_SUCCESS_REDIRECT_URL,
        status_code=status.HTTP_303_SEE_OTHER,
    )
    set_auth_cookies(
        redirect,
        access_token=auth_result.tokens["access_token"],
        refresh_token=auth_result.tokens["refresh_token"],
    )
    redirect.delete_cookie("oauth_state", path="/", domain=settings.COOKIE_DOMAIN)
    redirect.delete_cookie("oauth_nonce", path="/", domain=settings.COOKIE_DOMAIN)
    return redirect


@router.post("/refresh")
async def refresh_access_token(request: Request) -> JSONResponse:
    """Rotate the refresh token and issue a fresh token pair."""
    tokens = await refresh_user_session(request.cookies.get("refresh_token"))

    response = JSONResponse({"message": "Token refreshed"})
    set_auth_cookies(
        response,
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
    )
    return response


@router.post("/logout")
async def logout(request: Request) -> JSONResponse:
    """Revoke the current refresh token and clear auth cookies."""
    await revoke_refresh_token_from_cookie(request.cookies.get("refresh_token"))

    response = JSONResponse({"message": "Logged out"})
    clear_auth_cookies(response)
    response.delete_cookie("oauth_state", path="/", domain=settings.COOKIE_DOMAIN)
    response.delete_cookie("oauth_nonce", path="/", domain=settings.COOKIE_DOMAIN)
    return response


@router.get("/jwks")
async def jwks() -> dict[str, Any]:
    """Expose the public JSON Web Key Set for JWT verification.

    External services can use this key set to verify tokens issued by this
    service.
    """
    return build_jwks()


@router.post("/signup", response_model=UserResponse, status_code=201)
async def signup(body: SignUpRequest, response: Response, db: DbSession):
    """Register a new user using email and password."""

    auth_result = await signup_user(
        db,
        email=body.email,
        password=body.password,
        username=body.username,
    )

    set_auth_cookies(
        response,
        access_token=auth_result.tokens["access_token"],
        refresh_token=auth_result.tokens["refresh_token"],
    )

    return build_user_response(auth_result.user)


@router.post("/signin", response_model=UserResponse)
async def signin(body: SignInRequest, response: Response, db: DbSession):
    """Authenticate user using email and password."""

    auth_result = await signin_user(
        db,
        email=body.email,
        password=body.password,
    )

    set_auth_cookies(
        response,
        access_token=auth_result.tokens["access_token"],
        refresh_token=auth_result.tokens["refresh_token"],
    )

    return build_user_response(auth_result.user)


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(
    body: ForgotPasswordRequest,
    db: DbSession,
) -> JSONResponse:
    """Accept email and send password reset link if account exists."""
    await request_password_reset(
        db,
        email=body.email,
    )

    return JSONResponse(
        {
            "message": (
                "If an account with that email exists, a reset link has been sent."
            )
        }
    )


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
    body: ResetPasswordRequest,
    db: DbSession,
) -> JSONResponse:
    """Validate reset token and update password."""
    await complete_password_reset(
        db,
        token=body.token,
        new_password=body.new_password,
    )

    return JSONResponse({"message": "Password has been reset successfully."})
