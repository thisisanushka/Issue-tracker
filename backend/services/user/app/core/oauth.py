"""Google OAuth helper functions used by authentication routes.

The module builds authorization URLs, exchanges callback codes for tokens,
and validates Google ID token claims.
"""

from typing import Any

import httpx
from app.core.config import settings
from google.auth.transport.requests import Request
from google.oauth2 import id_token as google_id_token

_GOOGLE_AUTH_BASE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"


class OAuthError(Exception):
    """Raised when OAuth flow fails."""


def build_google_authorization_url(*, state: str, nonce: str) -> str:
    """Create the Google OAuth authorization URL with required parameters.

    State and nonce are included so callback handlers can validate request
    integrity and token freshness.
    """
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": settings.GOOGLE_OAUTH_SCOPES,
        "state": state,
        "nonce": nonce,
        "access_type": "offline",
        "prompt": "consent",
    }
    query = httpx.QueryParams(params)
    return f"{_GOOGLE_AUTH_BASE_URL}?{query}"


async def exchange_code_for_tokens(code: str) -> dict[str, Any]:
    """Exchange an OAuth authorization code for Google token payloads.

    Raises OAuthError when Google returns a non-success response.
    """
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(_GOOGLE_TOKEN_URL, data=data)

    if response.status_code != 200:
        raise OAuthError("Failed to exchange OAuth authorization code")

    return response.json()


def verify_google_id_token(id_token: str, *, nonce: str) -> dict[str, Any]:
    """Validate Google ID token signature, audience, and nonce.

    Returns decoded claims and enforces email presence for local account
    linking.
    """
    try:
        claims = google_id_token.verify_oauth2_token(
            id_token,
            Request(),
            settings.GOOGLE_CLIENT_ID,
        )
    except ValueError as exc:
        raise OAuthError("Invalid Google ID token") from exc

    if claims.get("nonce") != nonce:
        raise OAuthError("Invalid OAuth nonce")

    email = claims.get("email")
    if not email:
        raise OAuthError("Google account does not include email")

    return claims
