from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import hmac
import json
import os
import secrets
import time


DEFAULT_TOKEN_TTL_SECONDS = 3600
PBKDF2_ITERATIONS = 600_000
SALT_BYTES = 16
SECRET_ENV_VAR = "AUTH_SECRET_KEY"
DEV_FALLBACK_SECRET = "dev-only-insecure-secret-change-me-in-production"


class TokenError(Exception):
    """Raised when a bearer token is malformed, expired, or invalid."""


@dataclass(frozen=True)
class TokenPayload:
    """Verified claims extracted from a signed bearer token."""

    sub: int
    role: str
    iat: int
    exp: int


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode((data + padding).encode("ascii"))


def _get_signing_key() -> bytes:
    secret = os.getenv(SECRET_ENV_VAR)
    if secret:
        return secret.encode("utf-8")
    return DEV_FALLBACK_SECRET.encode("utf-8")


def hash_password(
    password: str,
    *,
    iterations: int = PBKDF2_ITERATIONS,
) -> str:
    """Hash a plaintext password using PBKDF2-HMAC-SHA256 with a random salt."""
    if not password:
        raise ValueError("Password must not be empty.")
    if iterations < 100_000:
        raise ValueError("PBKDF2 iteration count is too low.")

    salt = secrets.token_bytes(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return (
        f"pbkdf2_sha256${iterations}$"
        f"{_b64url_encode(salt)}${_b64url_encode(digest)}"
    )


def verify_password(password: str, encoded_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    if not password or not encoded_hash:
        return False

    try:
        algorithm, iterations_str, salt_b64, digest_b64 = encoded_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_str)
        if iterations <= 0:
            return False
        salt = _b64url_decode(salt_b64)
        expected_digest = _b64url_decode(digest_b64)
    except (ValueError, TypeError):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def _sign_segment(signing_input: bytes, secret: bytes) -> str:
    signature = hmac.new(secret, signing_input, hashlib.sha256).digest()
    return _b64url_encode(signature)


def create_access_token(
    *,
    user_id: int,
    role: str,
    ttl_seconds: int = DEFAULT_TOKEN_TTL_SECONDS,
    now: int | None = None,
) -> str:
    """Create a compact HMAC-SHA256 signed token with user claims and expiry."""
    if ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be positive.")

    issued_at = int(time.time()) if now is None else int(now)
    expires_at = issued_at + int(ttl_seconds)

    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": int(user_id),
        "role": str(role),
        "iat": issued_at,
        "exp": expires_at,
    }

    header_b64 = _b64url_encode(
        json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    payload_b64 = _b64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig_b64 = _sign_segment(signing_input, _get_signing_key())

    return f"{header_b64}.{payload_b64}.{sig_b64}"


def decode_access_token(
    token: str,
    *,
    now: int | None = None,
) -> TokenPayload:
    """Verify signature and expiration of a signed token and return its claims."""
    if not token or not isinstance(token, str):
        raise TokenError("Token is missing.")

    parts = token.split(".")
    if len(parts) != 3:
        raise TokenError("Malformed token format.")

    header_b64, payload_b64, sig_b64 = parts
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_sig_b64 = _sign_segment(signing_input, _get_signing_key())

    if not hmac.compare_digest(
        sig_b64.encode("ascii"),
        expected_sig_b64.encode("ascii"),
    ):
        raise TokenError("Invalid token signature.")

    try:
        header = json.loads(_b64url_decode(header_b64).decode("utf-8"))
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except (ValueError, TypeError, UnicodeDecodeError) as exc:
        raise TokenError("Invalid token encoding.") from exc

    if not isinstance(header, dict) or header.get("alg") != "HS256":
        raise TokenError("Unsupported token algorithm.")

    if not isinstance(payload, dict):
        raise TokenError("Invalid token claims.")

    try:
        sub = int(payload["sub"])
        role = str(payload["role"])
        iat = int(payload["iat"])
        exp = int(payload["exp"])
    except (KeyError, ValueError, TypeError) as exc:
        raise TokenError("Missing or invalid token claims.") from exc

    if not role:
        raise TokenError("Token role cannot be empty.")

    current_time = int(time.time()) if now is None else int(now)
    if current_time >= exp:
        raise TokenError("Token has expired.")

    return TokenPayload(sub=sub, role=role, iat=iat, exp=exp)