from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from app.models.auth import SignInRequest, SignUpRequest
from app.service import auth_service
from fastapi import HTTPException, status


@pytest.mark.asyncio
async def test_issue_session_tokens_from_claims_happy_path(fake_db_session):
    # Arrange (purpose: token issue persists refresh metadata)
    create_token_mock = MagicMock(
        side_effect=[
            ("access-token", "a-jti", datetime.now(UTC)),
            ("refresh-token", "r-jti", datetime.now(UTC)),
        ]
    )
    save_refresh_mock = AsyncMock()
    fingerprint_mock = MagicMock(return_value="fp-123")

    # Act
    with (
        pytest.MonkeyPatch.context() as mp,
    ):
        mp.setattr(auth_service, "create_token", create_token_mock)
        mp.setattr(auth_service, "save_refresh_token", save_refresh_mock)
        mp.setattr(auth_service, "refresh_token_fingerprint", fingerprint_mock)
        tokens = await auth_service.issue_session_tokens_from_claims(
            user_id=uuid4(),
            email="u@example.com",
            username="unit_user",
        )

    # Assert (expected behavior: refresh metadata stored and tokens returned)
    assert tokens.access_token == "access-token"
    assert tokens.refresh_token == "refresh-token"
    assert create_token_mock.call_count == 2
    save_refresh_mock.assert_awaited_once()
    fingerprint_mock.assert_called_once_with("refresh-token")


@pytest.mark.asyncio
async def test_rotate_refresh_token_revoked_raises_value_error():
    # Arrange (purpose: revoked token branch from missing redis record)
    sub = str(uuid4())
    parse_mock = MagicMock(return_value={"sub": sub, "email": "u@example.com"})
    get_refresh_mock = AsyncMock(return_value=None)

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "parse_token_cookie", parse_mock)
        mp.setattr(
            auth_service, "refresh_token_fingerprint", MagicMock(return_value="fp")
        )
        mp.setattr(auth_service, "get_refresh_token", get_refresh_mock)
        with pytest.raises(ValueError, match="revoked or expired"):
            await auth_service.rotate_refresh_token("refresh-token")

    get_refresh_mock.assert_awaited_once_with("fp")


@pytest.mark.asyncio
async def test_resolve_google_claims_state_mismatch_raises_http_400():
    # Arrange (purpose: oauth state validation failure)
    # Act / Assert
    with pytest.raises(HTTPException) as exc:
        await auth_service.resolve_google_claims(
            code="abc",
            state="state-A",
            expected_state="state-B",
            nonce="nonce",
        )
    assert exc.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "state validation failed" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_authenticate_google_callback_rolls_back_on_exception(fake_db_session):
    # Arrange (purpose: exception handling/cleanup; mocked: claim resolver)
    fake_db_session.rollback = AsyncMock()
    resolver = AsyncMock(side_effect=RuntimeError("oauth downstream failure"))

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "resolve_google_claims", resolver)
        with pytest.raises(RuntimeError, match="oauth downstream failure"):
            await auth_service.authenticate_google_callback(
                fake_db_session,
                code="x",
                state="s",
                expected_state="s",
                nonce="n",
            )
    fake_db_session.rollback.assert_awaited_once()
    fake_db_session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_signup_user_duplicate_email_raises_http_400(fake_db_session):
    # Arrange (purpose: duplicate email validation failure)
    get_email = AsyncMock(return_value=SimpleNamespace(id=uuid4()))

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "get_user_by_email", get_email)
        with pytest.raises(HTTPException) as exc:
            await auth_service.signup_user(
                fake_db_session,
                email=SignUpRequest(
                    email="exists@example.com", password="pw", username="name"
                ).email,
                password="pw",
                username="name",
            )
    assert exc.value.status_code == 400
    assert "Email already registered" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_signin_user_invalid_password_raises_http_401(fake_db_session):
    # Arrange (purpose: auth failure branch; mocked: repo + password verifier)
    user_obj = SimpleNamespace(id=uuid4(), email="u@example.com", password="hashed")
    get_email = AsyncMock(return_value=user_obj)
    verify_password = MagicMock(return_value=False)

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "get_user_by_email", get_email)
        mp.setattr(auth_service, "verify_password", verify_password)
        with pytest.raises(HTTPException) as exc:
            await auth_service.signin_user(
                fake_db_session,
                email=SignInRequest(email="u@example.com", password="bad").email,
                password="bad",
            )
    assert exc.value.status_code == 401
    assert "Invalid credentials" in str(exc.value.detail)
    verify_password.assert_called_once()


@pytest.mark.asyncio
async def test_refresh_user_session_maps_value_error_to_http_401():
    # Arrange (purpose: exception mapping; mocked: rotate_refresh_token)
    rotate = AsyncMock(side_effect=ValueError("Refresh token is revoked or expired"))

    # Act / Assert
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "rotate_refresh_token", rotate)
        with pytest.raises(HTTPException) as exc:
            await auth_service.refresh_user_session("refresh-token")
    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "revoked or expired" in str(exc.value.detail)
    rotate.assert_awaited_once_with("refresh-token")


def test_set_auth_cookies_sets_access_and_refresh_cookies(fake_response_cookie_writer):
    # Arrange (purpose: cookie side-effect behavior; mocked: response cookie writer)
    # Act
    auth_service.set_auth_cookies(
        fake_response_cookie_writer,
        access_token="access-token",
        refresh_token="refresh-token",
    )

    # Assert
    assert fake_response_cookie_writer.set_cookie.call_count == 2
    keys = [
        call.kwargs["key"]
        for call in fake_response_cookie_writer.set_cookie.call_args_list
    ]
    assert "access_token" in keys
    assert "refresh_token" in keys
