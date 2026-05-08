from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from app.service import auth_service
from fastapi import HTTPException, status


@pytest.mark.asyncio
async def test_issue_session_tokens_delegates_to_claims_builder():
    # Arrange (coverage gap: wrapper delegation function)
    user = SimpleNamespace(id=uuid4(), email="u@example.com", username="user")
    tokens = SimpleNamespace(
        access_token="a", refresh_token="r", refresh_expires_at=datetime.now(UTC)
    )
    with pytest.MonkeyPatch.context() as mp:
        delegate = AsyncMock(return_value=tokens)
        mp.setattr(auth_service, "issue_session_tokens_from_claims", delegate)

        # Act
        result = await auth_service.issue_session_tokens(user)

    # Assert
    assert result is tokens
    delegate.assert_awaited_once()


@pytest.mark.asyncio
async def test_rotate_refresh_token_happy_path_deletes_old_and_issues_new():
    # Arrange (coverage gap: successful rotation path)
    uid = str(uuid4())
    payload = {"sub": uid, "email": "u@example.com", "username": "user"}
    tokens = SimpleNamespace(
        access_token="a", refresh_token="r", refresh_expires_at=datetime.now(UTC)
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "parse_token_cookie", MagicMock(return_value=payload))
        mp.setattr(
            auth_service, "refresh_token_fingerprint", MagicMock(return_value="fp")
        )
        mp.setattr(
            auth_service, "get_refresh_token", AsyncMock(return_value={"jti": "1"})
        )
        delete_mock = AsyncMock()
        issue_mock = AsyncMock(return_value=tokens)
        mp.setattr(auth_service, "delete_refresh_token", delete_mock)
        mp.setattr(auth_service, "issue_session_tokens_from_claims", issue_mock)

        # Act
        subject, result_tokens = await auth_service.rotate_refresh_token("refresh")

    # Assert
    assert str(subject) == uid
    assert result_tokens is tokens
    delete_mock.assert_awaited_once_with("fp")
    issue_mock.assert_awaited_once()


@pytest.mark.asyncio
async def test_revoke_refresh_token_from_cookie_invalid_token_returns_without_delete():
    # Arrange (coverage gap: safe-noop exception branch)
    delete_mock = AsyncMock()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            auth_service,
            "parse_token_cookie",
            MagicMock(side_effect=HTTPException(status_code=401, detail="bad")),
        )
        mp.setattr(auth_service, "delete_refresh_token", delete_mock)

        # Act
        await auth_service.revoke_refresh_token_from_cookie("bad-refresh")

    # Assert
    delete_mock.assert_not_awaited()


def test_prepare_google_login_missing_credentials_raises_500():
    # Arrange / Act / Assert (coverage gap: credential guard branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service.settings, "GOOGLE_CLIENT_ID", "")
        mp.setattr(auth_service.settings, "GOOGLE_CLIENT_SECRET", "")
        with pytest.raises(HTTPException) as exc:
            auth_service.prepare_google_login()
    assert exc.value.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


def test_prepare_google_login_happy_path_builds_context():
    # Arrange (coverage gap: google login happy branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service.settings, "GOOGLE_CLIENT_ID", "cid")
        mp.setattr(auth_service.settings, "GOOGLE_CLIENT_SECRET", "secret")
        mp.setattr(auth_service, "generate_state", lambda: "state-1")
        mp.setattr(auth_service, "generate_nonce", lambda: "nonce-1")
        mp.setattr(
            auth_service,
            "build_google_authorization_url",
            lambda state, nonce: f"https://x?state={state}&nonce={nonce}",
        )

        # Act
        result = auth_service.prepare_google_login()

    # Assert
    assert result.state == "state-1"
    assert result.nonce == "nonce-1"
    assert "state-1" in result.authorization_url


@pytest.mark.asyncio
async def test_resolve_google_claims_missing_params_raises_400():
    # Arrange / Act / Assert (coverage gap: missing callback params)
    with pytest.raises(HTTPException) as exc:
        await auth_service.resolve_google_claims(
            code=None, state="s", expected_state="s", nonce="n"
        )
    assert exc.value.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.asyncio
async def test_resolve_google_claims_missing_id_token_raises_400():
    # Arrange (coverage gap: token_data without id_token branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "exchange_code_for_tokens", AsyncMock(return_value={}))
        with pytest.raises(HTTPException) as exc:
            await auth_service.resolve_google_claims(
                code="code", state="s", expected_state="s", nonce="n"
            )
    assert exc.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "missing id_token" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_authenticate_google_callback_existing_user_updates_profile(
    fake_db_session,
):
    # Arrange (coverage gap: existing-user branch in oauth callback)
    existing = SimpleNamespace(id=uuid4(), email="u@example.com", username="user")
    tokens = SimpleNamespace(
        access_token="a", refresh_token="r", refresh_expires_at=datetime.now(UTC)
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            auth_service,
            "resolve_google_claims",
            AsyncMock(
                return_value={
                    "email": "U@Example.com",
                    "sub": "g-sub",
                    "picture": "pic",
                }
            ),
        )
        mp.setattr(auth_service, "get_user_by_email", AsyncMock(return_value=existing))
        update_mock = AsyncMock(return_value=existing)
        mp.setattr(auth_service, "update_google_profile", update_mock)
        mp.setattr(auth_service, "issue_session_tokens", AsyncMock(return_value=tokens))

        # Act
        result = await auth_service.authenticate_google_callback(
            fake_db_session,
            code="c",
            state="s",
            expected_state="s",
            nonce="n",
        )

    # Assert
    assert result.user is existing
    update_mock.assert_awaited_once()
    fake_db_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_signup_user_username_taken_raises_400(fake_db_session):
    # Arrange (coverage gap: username taken branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "get_user_by_email", AsyncMock(return_value=None))
        mp.setattr(
            auth_service,
            "get_user_by_username",
            AsyncMock(return_value=SimpleNamespace(id=uuid4())),
        )
        with pytest.raises(HTTPException) as exc:
            await auth_service.signup_user(
                fake_db_session,
                email="u@example.com",
                password="pw",
                username="Taken Name",
            )
    assert exc.value.status_code == 400
    assert "Username already taken" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_signin_user_missing_password_on_account_raises_401(fake_db_session):
    # Arrange (coverage gap: account without local password branch)
    user_obj = SimpleNamespace(id=uuid4(), email="u@example.com", password=None)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(auth_service, "get_user_by_email", AsyncMock(return_value=user_obj))
        with pytest.raises(HTTPException) as exc:
            await auth_service.signin_user(
                fake_db_session, email="u@example.com", password="pw"
            )
    assert exc.value.status_code == 401


def test_clear_auth_cookies_invokes_delete_cookie_twice(fake_response_cookie_writer):
    # Arrange / Act (coverage gap: cookie clear helper branch)
    auth_service.clear_auth_cookies(fake_response_cookie_writer)

    # Assert
    assert fake_response_cookie_writer.delete_cookie.call_count == 2


def test_error_redirect_url_encodes_error_param():
    # Arrange / Act (coverage gap: redirect-url helper)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            auth_service.settings,
            "FRONTEND_ERROR_REDIRECT_URL",
            "http://frontend/error",
        )
        url = auth_service.error_redirect_url("token invalid")

    # Assert
    assert url.startswith("http://frontend/error?")
    assert "error=token+invalid" in url
