from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from app.core import oauth, redis_client


@pytest.mark.asyncio
async def test_redis_client_init_and_close_and_get():
    # Arrange
    fake = SimpleNamespace(ping=AsyncMock(), aclose=AsyncMock())
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(redis_client.aioredis, "Redis", lambda **kwargs: fake)

        # Act
        await redis_client.init_redis()
        got = redis_client.get_redis()
        await redis_client.close_redis()

    # Assert
    assert got is fake
    fake.ping.assert_awaited_once()
    fake.aclose.assert_awaited_once()


def test_redis_client_get_raises_when_uninitialized():
    # Arrange / Act / Assert
    with pytest.raises(RuntimeError, match="not initialised"):
        redis_client.get_redis()


def test_oauth_verify_google_id_token_missing_email_raises():
    # Arrange
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            oauth.google_id_token,
            "verify_oauth2_token",
            MagicMock(return_value={"nonce": "n"}),
        )

        # Act / Assert
        with pytest.raises(oauth.OAuthError, match="does not include email"):
            oauth.verify_google_id_token("id-token", nonce="n")


def test_oauth_verify_google_id_token_value_error_wrapped():
    # Arrange
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            oauth.google_id_token,
            "verify_oauth2_token",
            MagicMock(side_effect=ValueError("bad token")),
        )

        # Act / Assert
        with pytest.raises(oauth.OAuthError, match="Invalid Google ID token"):
            oauth.verify_google_id_token("id-token", nonce="n")
