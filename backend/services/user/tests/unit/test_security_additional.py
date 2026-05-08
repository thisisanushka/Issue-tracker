from pathlib import Path
from unittest.mock import MagicMock

import pytest
from app.core import security
from app.core.security import TokenError
from fastapi import HTTPException


def test_token_ttl_invalid_type_raises_value_error():
    # Arrange / Act / Assert (coverage gap: unsupported token type branch)
    with pytest.raises(ValueError, match="Unsupported token type"):
        security._token_ttl("unknown")


def test_cookie_max_age_seconds_for_access_positive():
    # Arrange / Act (coverage gap: max-age helper path)
    value = security.cookie_max_age_seconds("access")

    # Assert
    assert isinstance(value, int)
    assert value > 0


def test_parse_token_cookie_wraps_token_error_as_http_401():
    # Arrange (coverage gap: TokenError -> HTTPException mapping)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(
            security, "decode_token", MagicMock(side_effect=TokenError("bad token"))
        )
        with pytest.raises(HTTPException) as exc:
            security.parse_token_cookie("jwt", expected_type="access")
    assert exc.value.status_code == 401
    assert "bad token" in str(exc.value.detail)


def test_decode_token_pyjwt_error_maps_to_token_error():
    # Arrange (coverage gap: pyjwt error branch)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(security, "_read_key", MagicMock(return_value=b"public-key"))
        mp.setattr(
            security.jwt,
            "decode",
            MagicMock(side_effect=security.jwt.PyJWTError("bad")),
        )
        with pytest.raises(TokenError, match="Invalid or expired token"):
            security.decode_token("jwt", "access")


def test_refresh_token_fingerprint_is_deterministic():
    # Arrange / Act (coverage gap: helper wrapper path)
    fp1 = security.refresh_token_fingerprint("token-x")
    fp2 = security.refresh_token_fingerprint("token-x")

    # Assert
    assert fp1 == fp2
    assert len(fp1) == 64


def test_metadata_jwks_response_includes_issuer_and_jwks():
    # Arrange (coverage gap: metadata wrapper path)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(security, "build_jwks", lambda: {"keys": [{"kid": "kid-1"}]})
        mp.setattr(security.settings, "JWT_ISSUER", "issuer-x")
        payload = security.metadata_jwks_response()

    # Assert
    assert payload["issuer"] == "issuer-x"
    assert payload["jwks"]["keys"][0]["kid"] == "kid-1"


def test_build_jwks_with_mocked_public_key_numbers():
    # Arrange (coverage gap: jwks assembly branch)
    class FakeNumbers:
        n = 65537
        e = 3

    class FakeKey:
        def public_numbers(self):
            return FakeNumbers()

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(security, "_public_key_object", lambda: FakeKey())
        mp.setattr(security.settings, "JWT_KEY_ID", "kid-1")
        mp.setattr(security.settings, "JWT_ALGORITHM", "RS256")

        # Act
        jwks = security.build_jwks()

    # Assert
    assert jwks["keys"][0]["kid"] == "kid-1"
    assert jwks["keys"][0]["kty"] == "RSA"


def test_resolve_key_path_handles_absolute_and_relative():
    # Arrange / Act (coverage gap: absolute path branch)
    absolute = security._resolve_key_path(str(Path("C:/tmp/abs.pem")))
    relative = security._resolve_key_path(".secrets/jwt_public.pem")

    # Assert
    assert absolute.is_absolute()
    assert relative.is_absolute()
