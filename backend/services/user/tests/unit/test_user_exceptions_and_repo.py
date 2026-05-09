from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from app.exceptions import auth as auth_ex
from app.exceptions import handlers as user_handlers
from app.exceptions import user as user_ex
from app.exceptions.base import AppException
from app.repo import redis_token_repo, user_repo
from fastapi import FastAPI


def test_user_exception_classes_have_expected_status_and_messages():
    # Arrange / Act
    e1 = auth_ex.InvalidCredentialsError()
    e2 = auth_ex.PasswordNotSetError()
    e3 = auth_ex.InvalidOrExpiredTokenError()
    e4 = auth_ex.MissingRefreshTokenError()
    u1 = user_ex.EmailAlreadyRegisteredError()
    u2 = user_ex.UserNotFoundError()
    u3 = user_ex.UsernameAlreadyTakenError()

    # Assert
    assert (e1.status_code, e2.status_code, e3.status_code, e4.status_code) == (
        401,
        401,
        401,
        401,
    )
    assert (u1.status_code, u2.status_code, u3.status_code) == (409, 404, 409)


@pytest.mark.asyncio
async def test_user_exception_handler_maps_app_exception_to_json_detail():
    # Arrange
    app = FastAPI()
    user_handlers.register_exception_handlers(app)
    handler = app.exception_handlers[AppException]

    # Act
    response = await handler(SimpleNamespace(), AppException("boom", status_code=418))

    # Assert
    assert response.status_code == 418
    assert b"boom" in response.body


@pytest.mark.asyncio
async def test_user_repo_getters_and_search_return_expected_shapes(fake_db_session):
    # Arrange
    scalar_res = SimpleNamespace(scalar_one_or_none=lambda: "user-obj")
    all_res = SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ["u1", "u2"]))
    fake_db_session.execute = AsyncMock(
        side_effect=[scalar_res, scalar_res, scalar_res, all_res]
    )

    # Act
    u1 = await user_repo.get_user_by_email(fake_db_session, "a@example.com")
    u2 = await user_repo.get_user_by_username(fake_db_session, "alice")
    u3 = await user_repo.get_user_by_id(fake_db_session, "id-1")
    users = await user_repo.search_users_by_username(fake_db_session, "al")

    # Assert
    assert u1 == "user-obj" and u2 == "user-obj" and u3 == "user-obj"
    assert users == ["u1", "u2"]


@pytest.mark.asyncio
async def test_user_repo_create_and_update_helpers_call_flush_refresh(fake_db_session):
    # Arrange
    fake_db_session.flush = AsyncMock()
    fake_db_session.refresh = AsyncMock()
    existing = SimpleNamespace(google_sub=None, avatar=None)

    # Act
    await user_repo.create_google_user(
        fake_db_session,
        email="a@example.com",
        google_sub="sub",
        username="alice",
        avatar="pic",
    )
    await user_repo.update_google_profile(
        fake_db_session, user=existing, google_sub="new-sub", avatar="new-pic"
    )
    await user_repo.create_email_user(
        fake_db_session,
        email="b@example.com",
        password_hash="hash",
        username="bob",
    )

    # Assert
    assert fake_db_session.add.call_count == 2
    assert fake_db_session.flush.await_count == 3
    assert fake_db_session.refresh.await_count == 3
    assert existing.google_sub == "new-sub"


@pytest.mark.asyncio
async def test_redis_token_repo_save_get_delete_and_key_paths():
    # Arrange
    client = SimpleNamespace(
        setex=AsyncMock(), get=AsyncMock(return_value='{"jti":"1"}'), delete=AsyncMock()
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(redis_token_repo, "get_redis", lambda: client)

        # Act
        await redis_token_repo.save_refresh_token(
            fingerprint="fp",
            jti="j1",
            user_id="u1",
            email="u@example.com",
            username="user",
            ttl=SimpleNamespace(total_seconds=lambda: 10),
        )
        data = await redis_token_repo.get_refresh_token("fp")
        await redis_token_repo.delete_refresh_token("fp")

    # Assert
    assert redis_token_repo._key("fp") == "rt:fp"
    client.setex.assert_awaited_once()
    assert data["jti"] == "1"
    client.delete.assert_awaited_once_with("rt:fp")


@pytest.mark.asyncio
async def test_redis_token_repo_get_missing_returns_none():
    # Arrange
    client = SimpleNamespace(get=AsyncMock(return_value=None))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(redis_token_repo, "get_redis", lambda: client)

        # Act
        data = await redis_token_repo.get_refresh_token("missing")

    # Assert
    assert data is None
