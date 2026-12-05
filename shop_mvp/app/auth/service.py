from __future__ import annotations

import json
import psycopg
from psycopg.rows import dict_row

from app.auth.schemas import UserRole
from app.auth.security import (
    DEFAULT_TOKEN_TTL_SECONDS,
    create_access_token,
    hash_password,
    verify_password,
)


class AuthError(Exception):
    """Base exception for authentication failures."""


class EmailAlreadyExistsError(AuthError):
    """Raised when attempting to register with an email already in use."""


class InvalidCredentialsError(AuthError):
    """Raised when email or password verification fails."""


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def register_customer(
    conn: psycopg.Connection,
    *,
    email: str,
    password: str,
) -> dict:
    """Register a new customer with PBKDF2 password hash and audit log."""
    normalized_email = _normalize_email(email)
    password_hash = hash_password(password)

    with conn.cursor(row_factory=dict_row) as cur:
        existing = cur.execute(
            "SELECT id FROM users WHERE LOWER(email) = %s",
            (normalized_email,),
        ).fetchone()
        if existing is not None:
            raise EmailAlreadyExistsError("Email is already registered.")

        user_row = cur.execute(
            """
            INSERT INTO users (email, password_hash, role)
            VALUES (%s, %s, %s)
            RETURNING id, email, role, created_at
            """,
            (normalized_email, password_hash, UserRole.CUSTOMER.value),
        ).fetchone()
        assert user_row is not None

        cur.execute(
            """
            INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
            VALUES (%s, %s, %s, %s, %s::jsonb)
            """,
            (
                user_row["id"],
                "USER_REGISTERED",
                "user",
                str(user_row["id"]),
                json.dumps({"email": normalized_email, "role": UserRole.CUSTOMER.value}),
            ),
        )

    return dict(user_row)


def authenticate_user(
    conn: psycopg.Connection,
    *,
    email: str,
    password: str,
    ttl_seconds: int = DEFAULT_TOKEN_TTL_SECONDS,
) -> tuple[dict, str, int]:
    """Authenticate email/password and return (user_dict, token, expires_in_seconds)."""
    normalized_email = _normalize_email(email)

    with conn.cursor(row_factory=dict_row) as cur:
        user_row = cur.execute(
            """
            SELECT id, email, password_hash, role, created_at
            FROM users
            WHERE LOWER(email) = %s
            """,
            (normalized_email,),
        ).fetchone()

    if user_row is None or not verify_password(password, user_row["password_hash"]):
        raise InvalidCredentialsError("Invalid email or password.")

    token = create_access_token(
        user_id=user_row["id"],
        role=str(user_row["role"]),
        ttl_seconds=ttl_seconds,
    )
    user_dict = {
        "id": user_row["id"],
        "email": user_row["email"],
        "role": user_row["role"],
        "created_at": user_row["created_at"],
    }
    return user_dict, token, ttl_seconds