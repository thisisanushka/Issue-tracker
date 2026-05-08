"""Reusable fixture builders for user-service unit tests."""

from datetime import UTC, datetime, timedelta

import pytest


@pytest.fixture
def fake_user_payload() -> dict[str, str]:
    """Purpose: canonical fake user payload for auth/profile tests.

    Usage example: payload = fake_user_payload
    Dependency isolated: external identity/user repo input contracts.
    Sync/async compatibility: both.
    """
    return {
        "id": "0d43e0a7-7f1b-48f1-bf3a-aa38ca9043dc",
        "email": "unit-user@example.com",
        "username": "unit_user",
    }


@pytest.fixture
def fake_google_claims() -> dict[str, str]:
    """Purpose: deterministic OAuth claims for callback-path isolation.

    Usage example: claims = fake_google_claims
    Dependency isolated: Google OAuth provider payload.
    Sync/async compatibility: both.
    """
    return {
        "sub": "google-sub-123",
        "email": "oauth-user@example.com",
        "picture": "https://cdn.example.com/u.png",
        "nonce": "nonce-123",
    }


@pytest.fixture
def fake_session_tokens_payload() -> dict[str, object]:
    """Purpose: token payload shape used by auth refresh/session helpers.

    Usage example: tokens = fake_session_tokens_payload
    Dependency isolated: JWT issuing/parsing boundaries.
    Sync/async compatibility: both.
    """
    now = datetime.now(UTC)
    return {
        "access_token": "access.jwt.token",
        "refresh_token": "refresh.jwt.token",
        "refresh_expires_at": now + timedelta(days=7),
    }
