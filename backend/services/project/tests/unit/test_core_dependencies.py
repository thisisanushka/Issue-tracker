from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from app.core import dependencies
from fastapi import HTTPException


def _request(headers=None, cookies=None, state_user=None):
    return SimpleNamespace(
        headers=headers or {},
        cookies=cookies or {},
        state=SimpleNamespace(user=state_user),
    )


def test_validate_claim_shape_missing_fields_raises_401():
    # Arrange / Act / Assert (coverage gap: validation failure branch)
    with pytest.raises(HTTPException) as exc:
        dependencies._validate_claim_shape({"sub": "1"})
    assert exc.value.status_code == 401


def test_extract_access_token_prefers_bearer_header():
    # Arrange / Act
    req = _request(
        headers={"authorization": "Bearer abc-token"},
        cookies={"access_token": "cookie-token"},
    )
    token = dependencies._extract_access_token(req)

    # Assert
    assert token == "abc-token"


def test_extract_access_token_falls_back_to_cookie():
    # Arrange / Act
    req = _request(headers={}, cookies={"access_token": "cookie-token"})
    token = dependencies._extract_access_token(req)

    # Assert
    assert token == "cookie-token"


def test_decode_access_token_wrong_token_type_raises_401():
    # Arrange (coverage gap: token_type guard branch)
    fake_jwks = MagicMock()
    fake_jwks.get_signing_key_from_jwt.return_value = SimpleNamespace(key="pub")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(dependencies, "_jwks_client", lambda: fake_jwks)
        mp.setattr(
            dependencies.jwt,
            "decode",
            MagicMock(
                return_value={
                    "token_type": "refresh",
                    "sub": "1",
                    "username": "u",
                    "email": "e",
                }
            ),
        )
        with pytest.raises(HTTPException) as exc:
            dependencies._decode_access_token("jwt")
    assert exc.value.status_code == 401
    assert "Expected access token" in str(exc.value.detail)


def test_decode_access_token_pyjwt_error_raises_401():
    # Arrange / Act / Assert (coverage gap: pyjwt exception branch)
    fake_jwks = MagicMock()
    fake_jwks.get_signing_key_from_jwt.return_value = SimpleNamespace(key="pub")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(dependencies, "_jwks_client", lambda: fake_jwks)
        mp.setattr(
            dependencies.jwt,
            "decode",
            MagicMock(side_effect=dependencies.jwt.PyJWTError("bad")),
        )
        with pytest.raises(HTTPException) as exc:
            dependencies._decode_access_token("jwt")
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_dep_uses_request_state_user():
    # Arrange / Act (coverage gap: request.state short-circuit)
    user = {"sub": "1", "username": "u", "email": "e"}
    req = _request(state_user=user)
    result = await dependencies.get_current_user_dep(req)

    # Assert
    assert result == user


@pytest.mark.asyncio
async def test_get_current_user_dep_missing_token_raises_401():
    # Arrange / Act / Assert (coverage gap: missing token branch)
    req = _request()
    with pytest.raises(HTTPException) as exc:
        await dependencies.get_current_user_dep(req)
    assert exc.value.status_code == 401
    assert "Missing access token" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_get_current_user_dep_decodes_token_when_present():
    # Arrange (coverage gap: decode path)
    req = _request(headers={"authorization": "Bearer token"})
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            dependencies,
            "_decode_access_token",
            lambda token: {"sub": "1", "username": "u", "email": "e"},
        )

        # Act
        result = await dependencies.get_current_user_dep(req)

    # Assert
    assert result["sub"] == "1"
