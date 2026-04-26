"""JWT and cookie security helpers for the user service.

This module creates and validates tokens, generates OAuth protection values,
and exposes JWKS metadata for downstream verification.
"""

import base64
import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import jwt
from app.core.config import settings
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException, status
from passlib.context import CryptContext


class TokenError(Exception):
    """Raised when a token is missing, invalid, or expired."""


def _resolve_key_path(path_value: str) -> Path:
    """Resolve a configured key path to an absolute filesystem path.

    Relative paths are interpreted from the service root to keep local and
    deployed behavior predictable.
    """
    path = Path(path_value)
    if path.is_absolute():
        return path

    service_root = Path(__file__).resolve().parent.parent.parent
    return (service_root / path).resolve()


def _read_key(path_value: str) -> bytes:
    """Load a PEM key file from disk and return raw bytes.

    A clear runtime error is raised if the configured key path is missing.
    """
    path = _resolve_key_path(path_value)
    if not path.exists():
        raise RuntimeError(f"JWT key file not found: {path}")
    return path.read_bytes()


def _public_key_object() -> rsa.RSAPublicKey:
    """Deserialize the configured public key and ensure it is RSA.

    JWKS generation requires RSA public key numbers, so non-RSA keys are
    rejected early.
    """
    public_key = serialization.load_pem_public_key(
        _read_key(settings.JWT_PUBLIC_KEY_PATH)
    )
    if not isinstance(public_key, rsa.RSAPublicKey):
        raise RuntimeError("Configured JWT public key is not an RSA public key")
    return public_key


def _base64url_uint(number: int) -> str:
    """Encode an integer as a base64url string without padding.

    This format is required for RSA modulus and exponent fields in JWKS.
    """
    byte_size = (number.bit_length() + 7) // 8
    raw = number.to_bytes(byte_size, byteorder="big")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _token_ttl(token_type: str) -> timedelta:
    """Return the configured lifetime for a token type.

    Access tokens use minute-based TTL, while refresh tokens use day-based
    TTL from settings.
    """
    if token_type == "access":
        return timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    if token_type == "refresh":
        return timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    raise ValueError(f"Unsupported token type: {token_type}")


def _fingerprint(token: str) -> str:
    """Create a deterministic SHA-256 fingerprint for token storage.

    Fingerprints let the database track refresh tokens without persisting
    raw token values.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_token(
    *, subject: str, email: str, role: str, token_type: str
) -> tuple[str, str, datetime]:
    """Create and sign a JWT with standard and domain-specific claims.

    Returns the encoded token, generated token id (jti), and expiry timestamp
    so callers can persist rotation metadata.
    """
    issued_at = datetime.now(UTC)
    expires_at = issued_at + _token_ttl(token_type)
    token_id = str(uuid.uuid4())

    payload = {
        "sub": subject,
        "email": email,
        "role": role,
        "token_type": token_type,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": int(issued_at.timestamp()),
        "nbf": int(issued_at.timestamp()),
        "exp": int(expires_at.timestamp()),
        "jti": token_id,
    }

    token = jwt.encode(
        payload,
        _read_key(settings.JWT_PRIVATE_KEY_PATH),
        algorithm=settings.JWT_ALGORITHM,
        headers={"kid": settings.JWT_KEY_ID},
    )
    return token, token_id, expires_at


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    """Verify a JWT and ensure the expected token_type claim.

    Signature, issuer, audience, and expiration are validated via PyJWT
    before claim checks are applied.
    """
    try:
        payload = jwt.decode(
            token,
            _read_key(settings.JWT_PUBLIC_KEY_PATH),
            algorithms=[settings.JWT_ALGORITHM],
            issuer=settings.JWT_ISSUER,
            audience=settings.JWT_AUDIENCE,
        )
    except jwt.PyJWTError as exc:
        raise TokenError("Invalid or expired token") from exc

    token_type = payload.get("token_type")
    if token_type != expected_type:
        raise TokenError(f"Expected {expected_type} token")

    return payload


def parse_token_cookie(token: str | None, *, expected_type: str) -> dict[str, Any]:
    """Parse a token from cookies and raise HTTP 401 on failure.

    This helper converts low-level token errors into consistent API-level
    authentication responses.
    """
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Missing {expected_type} token",
        )

    try:
        return decode_token(token, expected_type)
    except TokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc


def generate_state() -> str:
    """Generate a secure random OAuth state value.

    The value is stored in a cookie and compared in callback requests to
    protect against CSRF.
    """
    return secrets.token_urlsafe(32)


def generate_nonce() -> str:
    """Generate a secure random OAuth nonce value.

    The nonce is validated against the ID token claim to reduce replay risk.
    """
    return secrets.token_urlsafe(32)


def build_jwks() -> dict[str, Any]:
    """Build the JSON Web Key Set from the configured RSA public key.

    Clients and internal services use this key set to verify issued JWTs.
    """
    public_key = _public_key_object()
    numbers = public_key.public_numbers()

    key = {
        "kty": "RSA",
        "kid": settings.JWT_KEY_ID,
        "use": "sig",
        "alg": settings.JWT_ALGORITHM,
        "n": _base64url_uint(numbers.n),
        "e": _base64url_uint(numbers.e),
    }

    return {"keys": [key]}


def cookie_max_age_seconds(token_type: str) -> int:
    """Return cookie max-age for a token type in whole seconds.

    Cookie expiry is aligned with JWT expiry to avoid stale browser state.
    """
    ttl = _token_ttl(token_type)
    return int(ttl.total_seconds())


def refresh_token_fingerprint(token: str) -> str:
    """Public helper for deriving refresh token fingerprints.

    Keeps hashing logic centralized and consistent across service layers.
    """
    return _fingerprint(token)


def metadata_jwks_response() -> dict[str, Any]:
    """Return issuer metadata bundled with JWKS content.

    Useful for discovery-style integrations that need key material and issuer
    context in one payload.
    """
    return {
        "issuer": settings.JWT_ISSUER,
        "jwks": build_jwks(),
    }


_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Hash a plain text password using bcrypt.

    This ensures that raw passwords are never stored in the database.
    The returned hash is safe to persist and can be verified later
    during authentication.
    """
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against a stored hash.

    Compares the user-provided password with the hashed password stored
    in the database. Returns True if they match, otherwise False.
    """
    return _pwd_context.verify(plain_password, hashed_password)
