"""Small fake-data factories for user-service unit tests."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import uuid4


@dataclass(slots=True)
class FakeTokenBundle:
    access_token: str
    refresh_token: str
    refresh_expires_at: datetime


def build_fake_user(*, email: str = "factory-user@example.com") -> dict[str, str]:
    """Purpose: deterministic user-entity-like dict for service tests.

    Usage example: user = build_fake_user()
    Dependency isolated: repository/domain model dependency in service-layer tests.
    Sync/async compatibility: both.
    """
    seed = str(uuid4())
    return {
        "id": seed,
        "email": email.lower(),
        "username": f"user_{seed[:8]}",
    }


def build_fake_google_claims(*, nonce: str = "nonce-123") -> dict[str, str]:
    """Purpose: fake claims to isolate Google callback logic.

    Usage example: claims = build_fake_google_claims(nonce="abc")
    Dependency isolated: OAuth provider verification output.
    Sync/async compatibility: both.
    """
    seed = str(uuid4())
    return {
        "sub": f"google-{seed}",
        "email": f"oauth_{seed[:6]}@example.com",
        "picture": "https://cdn.example.com/avatar.png",
        "nonce": nonce,
    }


def build_fake_tokens() -> FakeTokenBundle:
    """Purpose: reusable token bundle for auth session-related unit tests.

    Usage example: tokens = build_fake_tokens()
    Dependency isolated: JWT/token issue and refresh orchestration.
    Sync/async compatibility: both.
    """
    now = datetime.now(UTC)
    return FakeTokenBundle(
        access_token=f"access-{uuid4()}",
        refresh_token=f"refresh-{uuid4()}",
        refresh_expires_at=now + timedelta(days=7),
    )
