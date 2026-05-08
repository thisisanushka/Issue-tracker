"""Reusable mock helpers for user-service unit tests."""

from dataclasses import dataclass
from unittest.mock import AsyncMock, MagicMock


@dataclass(slots=True)
class UserRepoMocks:
    get_user_by_email: AsyncMock
    get_user_by_username: AsyncMock
    get_user_by_id: AsyncMock
    create_email_user: AsyncMock
    create_google_user: AsyncMock
    update_google_profile: AsyncMock


def build_user_repo_mocks() -> UserRepoMocks:
    """Purpose: one-call bundle for repository function mocks.

    Usage example:
    repos = build_user_repo_mocks()
    repos.get_user_by_email.return_value = None
    Dependency isolated: user repository module calls.
    Sync/async compatibility: async.
    """
    return UserRepoMocks(
        get_user_by_email=AsyncMock(name="get_user_by_email"),
        get_user_by_username=AsyncMock(name="get_user_by_username"),
        get_user_by_id=AsyncMock(name="get_user_by_id"),
        create_email_user=AsyncMock(name="create_email_user"),
        create_google_user=AsyncMock(name="create_google_user"),
        update_google_profile=AsyncMock(name="update_google_profile"),
    )


@dataclass(slots=True)
class UserExternalMocks:
    redis_get: AsyncMock
    redis_setex: AsyncMock
    redis_delete: AsyncMock
    oauth_exchange: AsyncMock
    oauth_verify: MagicMock
    jwt_decode: MagicMock


def build_user_external_mocks() -> UserExternalMocks:
    """Purpose: isolate external integrations used by auth/security paths.

    Usage example:
    ext = build_user_external_mocks()
    ext.oauth_exchange.return_value = {...}
    Dependency isolated: Redis, OAuth provider, JWT decode.
    Sync/async compatibility: mixed (async + sync).
    """
    return UserExternalMocks(
        redis_get=AsyncMock(name="redis_get"),
        redis_setex=AsyncMock(name="redis_setex"),
        redis_delete=AsyncMock(name="redis_delete"),
        oauth_exchange=AsyncMock(name="exchange_code_for_tokens"),
        oauth_verify=MagicMock(name="verify_google_id_token"),
        jwt_decode=MagicMock(name="jwt_decode"),
    )
