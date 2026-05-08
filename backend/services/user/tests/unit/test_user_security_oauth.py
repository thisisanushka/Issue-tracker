from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from app.core import oauth, security
from app.core.security import TokenError
from app.service import user_service
from fastapi import HTTPException, status


@pytest.mark.asyncio
async def test_read_current_user_profile_user_not_found_raises_404(fake_db_session):
    # Arrange (purpose: profile lookup failure path; mocked: token parse + user repo)
    parser = MagicMock(return_value={"sub": "7f1fd0f2-7aad-4e38-9bfa-4fa66c6a16f1"})
    get_user = AsyncMock(return_value=None)

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(user_service, "parse_token_cookie", parser)
        mp.setattr(user_service, "get_user_by_id", get_user)
        with pytest.raises(HTTPException) as exc:
            await user_service.read_current_user_profile(
                fake_db_session, "access-token"
            )
    assert exc.value.status_code == status.HTTP_404_NOT_FOUND
    assert "User not found" in str(exc.value.detail)


def test_parse_token_cookie_missing_token_raises_401():
    # Arrange/Act/Assert (purpose: auth validation failure)
    with pytest.raises(HTTPException) as exc:
        security.parse_token_cookie(None, expected_type="access")
    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Missing access token" in str(exc.value.detail)


def test_decode_token_wrong_token_type_raises_token_error():
    # Arrange (purpose: token_type mismatch validation)
    jwt_decode = MagicMock(return_value={"token_type": "refresh"})

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(security.jwt, "decode", jwt_decode)
        mp.setattr(security, "_read_key", MagicMock(return_value=b"public-key"))
        with pytest.raises(TokenError, match="Expected access token"):
            security.decode_token("jwt-token", expected_type="access")


@pytest.mark.asyncio
async def test_exchange_code_for_tokens_non_200_raises_oauth_error():
    # Arrange (purpose: external API failure mapping; mocked: httpx client)
    response = SimpleNamespace(status_code=401, json=lambda: {})
    post = AsyncMock(return_value=response)

    class FakeClient:
        def __init__(self, timeout):
            self.timeout = timeout

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, *args, **kwargs):
            return await post(*args, **kwargs)

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(oauth.httpx, "AsyncClient", FakeClient)
        with pytest.raises(oauth.OAuthError, match="Failed to exchange"):
            await oauth.exchange_code_for_tokens("bad-code")


def test_verify_google_id_token_nonce_mismatch_raises_oauth_error():
    # Arrange (purpose: oauth nonce validation failure; mocked: google verifier)
    verify = MagicMock(return_value={"nonce": "unexpected", "email": "u@example.com"})

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(oauth.google_id_token, "verify_oauth2_token", verify)
        with pytest.raises(oauth.OAuthError, match="Invalid OAuth nonce"):
            oauth.verify_google_id_token("id-token", nonce="expected")
    verify.assert_called_once()


def test_build_google_authorization_url_contains_state_and_nonce():
    # Arrange / Act (purpose: deterministic URL composition)
    url = oauth.build_google_authorization_url(state="state-123", nonce="nonce-123")

    # Assert
    assert "state=state-123" in url
    assert "nonce=nonce-123" in url
    assert "response_type=code" in url
