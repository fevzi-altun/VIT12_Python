from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
import secrets


class SecurityConfigurationError(RuntimeError):
    """Raised when AUTH_SECRET_KEY is missing or insecure."""


PBKDF2_ITERATIONS = 310_000
DEFAULT_TOKEN_TTL_SECONDS = 3600


def get_secret_key() -> str:
    """Read the HMAC signing secret from environment variables."""
    secret = os.getenv("AUTH_SECRET_KEY", "").strip()
    if len(secret) < 32:
        raise SecurityConfigurationError(
            "AUTH_SECRET_KEY must be set and at least 32 characters long."
        )
    return secret


def hash_password(password: str) -> str:
    """Hash a plaintext password using PBKDF2-HMAC-SHA256 with a random salt.

    Stored format: ``pbkdf2_sha256$<iterations>$<salt_b64>$<hash_b64>``.
    """
    if not password:
        raise ValueError("Password must not be empty.")

    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    salt_b64 = base64.urlsafe_b64encode(salt).decode("ascii")
    digest_b64 = base64.urlsafe_b64encode(digest).decode("ascii")
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt_b64}${digest_b64}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2 hash in constant time."""
    try:
        scheme, iterations_str, salt_b64, digest_b64 = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        iterations = int(iterations_str)
        salt = base64.urlsafe_b64decode(salt_b64.encode("ascii"))
        expected_digest = base64.urlsafe_b64decode(digest_b64.encode("ascii"))
    except (ValueError, TypeError):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(encoded: str) -> bytes:
    padding = "=" * (-len(encoded) % 4)
    return base64.urlsafe_b64decode((encoded + padding).encode("ascii"))


def create_access_token(
    *,
    user_id: int,
    role: str,
    ttl_seconds: int = DEFAULT_TOKEN_TTL_SECONDS,
) -> str:
    """Create a signed, time-limited bearer token containing user identity and role."""
    secret = get_secret_key().encode("utf-8")
    exp_ts = int((datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)).timestamp())
    payload = {
        "sub": user_id,
        "role": role,
        "exp": exp_ts,
    }
    payload_segment = _b64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signature = hmac.new(
        secret,
        payload_segment.encode("ascii"),
        hashlib.sha256,
    ).digest()
    sig_segment = _b64url_encode(signature)
    return f"{payload_segment}.{sig_segment}"


def decode_access_token(token: str) -> dict:
    """Validate token signature and expiration, returning the decoded payload."""
    secret = get_secret_key().encode("utf-8")
    parts = token.split(".")
    if len(parts) != 2:
        raise ValueError("Malformed token format.")

    payload_segment, sig_segment = parts
    expected_sig = hmac.new(
        secret,
        payload_segment.encode("ascii"),
        hashlib.sha256,
    ).digest()

    try:
        provided_sig = _b64url_decode(sig_segment)
    except Exception as exc:
        raise ValueError("Invalid token signature encoding.") from exc

    if not hmac.compare_digest(expected_sig, provided_sig):
        raise ValueError("Invalid token signature.")

    try:
        payload = json.loads(_b64url_decode(payload_segment).decode("utf-8"))
    except Exception as exc:
        raise ValueError("Invalid token payload.") from exc

    exp = payload.get("exp")
    if not isinstance(exp, int):
        raise ValueError("Token missing expiration.")

    now_ts = int(datetime.now(timezone.utc).timestamp())
    if now_ts >= exp:
        raise ValueError("Token has expired.")

    return payload