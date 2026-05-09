from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from app.api.v1 import auth as auth_api
from app.api.v1 import user as user_api
from app.models.auth import SessionTokens, SignInRequest, SignUpRequest
from fastapi import Response


@pytest.mark.asyncio
async def test_auth_api_google_login_sets_oauth_cookies():
    # Arrange
    ctx = SimpleNamespace(
        authorization_url="https://accounts.google.com/auth",
        state="state-1",
        nonce="nonce-1",
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_api, "prepare_google_login", lambda: ctx)

        # Act
        response = await auth_api.google_login()

    # Assert
    assert response.status_code == 303
    assert response.headers["location"] == ctx.authorization_url
    set_cookie = response.headers.get("set-cookie", "")
    assert "oauth_state=state-1" in set_cookie


@pytest.mark.asyncio
async def test_auth_api_google_callback_failure_redirects_to_error():
    # Arrange
    request = SimpleNamespace(cookies={"oauth_state": "s", "oauth_nonce": "n"})
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            auth_api,
            "authenticate_google_callback",
            AsyncMock(side_effect=RuntimeError("oauth failed")),
        )
        mp.setattr(
            auth_api,
            "error_redirect_url",
            lambda msg: f"https://frontend/error?e={msg}",
        )

        # Act
        response = await auth_api.google_callback(
            request, db=AsyncMock(), code="c", state="s"
        )

    # Assert
    assert response.status_code == 303
    assert "frontend/error" in response.headers["location"]


@pytest.mark.asyncio
async def test_auth_api_google_callback_success_sets_auth_cookies_and_clears_oauth():
    # Arrange
    tokens = SessionTokens("a", "r", datetime.now(UTC))
    auth_result = SimpleNamespace(tokens=tokens)
    request = SimpleNamespace(cookies={"oauth_state": "s", "oauth_nonce": "n"})
    set_cookies = MagicMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            auth_api,
            "authenticate_google_callback",
            AsyncMock(return_value=auth_result),
        )
        mp.setattr(auth_api, "set_auth_cookies", set_cookies)
        mp.setattr(
            auth_api.settings,
            "FRONTEND_SUCCESS_REDIRECT_URL",
            "https://frontend/success",
        )

        # Act
        response = await auth_api.google_callback(
            request, db=AsyncMock(), code="c", state="s"
        )

    # Assert
    assert response.status_code == 303
    assert response.headers["location"] == "https://frontend/success"
    set_cookies.assert_called_once()
    cookie_header = response.headers.get("set-cookie", "")
    assert 'oauth_state=""' in cookie_header


@pytest.mark.asyncio
async def test_auth_api_refresh_calls_service_and_sets_cookies():
    # Arrange
    request = SimpleNamespace(cookies={"refresh_token": "refresh"})
    tokens = SessionTokens("a2", "r2", datetime.now(UTC))
    set_auth = MagicMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_api, "refresh_user_session", AsyncMock(return_value=tokens))
        mp.setattr(auth_api, "set_auth_cookies", set_auth)

        # Act
        response = await auth_api.refresh_access_token(request)

    # Assert
    assert response.status_code == 200
    set_auth.assert_called_once()


@pytest.mark.asyncio
async def test_auth_api_logout_revokes_and_clears():
    # Arrange
    request = SimpleNamespace(cookies={"refresh_token": "refresh"})
    revoke = AsyncMock()
    clear = MagicMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_api, "revoke_refresh_token_from_cookie", revoke)
        mp.setattr(auth_api, "clear_auth_cookies", clear)

        # Act
        response = await auth_api.logout(request)

    # Assert
    assert response.status_code == 200
    revoke.assert_awaited_once_with("refresh")
    clear.assert_called_once()


@pytest.mark.asyncio
async def test_auth_api_jwks_returns_build_jwks_output():
    # Arrange
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_api, "build_jwks", lambda: {"keys": [{"kid": "k1"}]})

        # Act
        payload = await auth_api.jwks()

    # Assert
    assert payload["keys"][0]["kid"] == "k1"


@pytest.mark.asyncio
async def test_auth_api_signup_calls_service_sets_cookie_and_builds_response():
    # Arrange
    response = Response()
    body = SignUpRequest(email="u@example.com", password="pw", username="u")
    auth_result = SimpleNamespace(
        user=SimpleNamespace(id="1", email="u@example.com", username="u"),
        tokens=SessionTokens("a", "r", datetime.now(UTC)),
    )
    set_auth = MagicMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_api, "signup_user", AsyncMock(return_value=auth_result))
        mp.setattr(auth_api, "set_auth_cookies", set_auth)
        mp.setattr(
            auth_api,
            "build_user_response",
            lambda user: {"id": "1", "email": user.email, "username": user.username},
        )

        # Act
        payload = await auth_api.signup(body, response, db=AsyncMock())

    # Assert
    assert payload["email"] == "u@example.com"
    set_auth.assert_called_once()


@pytest.mark.asyncio
async def test_auth_api_signin_calls_service_sets_cookie_and_builds_response():
    # Arrange
    response = Response()
    body = SignInRequest(email="u@example.com", password="pw")
    auth_result = SimpleNamespace(
        user=SimpleNamespace(id="1", email="u@example.com", username="u"),
        tokens=SessionTokens("a", "r", datetime.now(UTC)),
    )
    set_auth = MagicMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_api, "signin_user", AsyncMock(return_value=auth_result))
        mp.setattr(auth_api, "set_auth_cookies", set_auth)
        mp.setattr(
            auth_api,
            "build_user_response",
            lambda user: {"id": "1", "email": user.email, "username": user.username},
        )

        # Act
        payload = await auth_api.signin(body, response, db=AsyncMock())

    # Assert
    assert payload["username"] == "u"
    set_auth.assert_called_once()


@pytest.mark.asyncio
async def test_user_api_me_delegates_to_service():
    # Arrange
    request = SimpleNamespace(cookies={"access_token": "a"})
    service = AsyncMock(return_value={"id": "1"})
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(user_api, "read_current_user_profile", service)

        # Act
        result = await user_api.me(request, db=AsyncMock())

    # Assert
    assert result == {"id": "1"}
    service.assert_awaited_once()


@pytest.mark.asyncio
async def test_user_api_search_validates_token_and_maps_users():
    # Arrange
    request = SimpleNamespace(cookies={"access_token": "a"})
    user = SimpleNamespace(id=1, username="alice", email="a@example.com")
    parse = MagicMock()
    search = AsyncMock(return_value=[user])
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(user_api, "parse_token_cookie", parse)
        mp.setattr(user_api, "search_users_by_username", search)

        # Act
        result = await user_api.search_users(request, db=AsyncMock(), q="ali")

    # Assert
    parse.assert_called_once_with("a", expected_type="access")
    search.assert_awaited_once()
    assert result[0].username == "alice"
