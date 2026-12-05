from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
import pytest
import psycopg
from psycopg.rows import dict_row

from app.auth.dependencies import get_current_user, require_admin, require_customer
from app.auth.schemas import AuthenticatedUser, UserRole
from app.auth.security import create_access_token, decode_access_token
from app.auth.service import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    authenticate_user,
    register_customer,
)
from app.db import get_db


@pytest.fixture(autouse=True)
def _configure_auth_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    """Provide a deterministic test signing secret for token creation and verification."""
    monkeypatch.setenv("AUTH_SECRET_KEY", "test-secret-key-at-least-32-chars-long!!")


def _unique_email() -> str:
    return f"test_{uuid4().hex[:10]}@example.com"


def test_register_customer_creates_user_and_audit_log(
    db_conn: psycopg.Connection,
) -> None:
    """Verify registration normalizes email, assigns CUSTOMER role, and logs audit event."""
    raw_email = f"  {uuid4().hex[:8]}@Example.COM  "
    user = register_customer(
        db_conn,
        email=raw_email,
        password="StrongPassword123!",
    )

    assert user["email"] == raw_email.strip().lower()
    assert user["role"] == UserRole.CUSTOMER.value
    assert isinstance(user["id"], int)

    with db_conn.cursor(row_factory=dict_row) as cur:
        stored_user = cur.execute(
            "SELECT id, email, password_hash, role FROM users WHERE id = %s",
            (user["id"],),
        ).fetchone()
        audit_row = cur.execute(
            """
            SELECT actor_user_id, action, entity_type, entity_id, details
            FROM audit_logs
            WHERE entity_type = 'user' AND entity_id = %s AND action = 'USER_REGISTERED'
            """,
            (str(user["id"]),),
        ).fetchone()

    assert stored_user is not None
    assert stored_user["password_hash"].startswith("pbkdf2_sha256$")
    assert "StrongPassword123!" not in stored_user["password_hash"]
    assert audit_row is not None
    assert audit_row["actor_user_id"] == user["id"]


def test_register_customer_rejects_duplicate_email_case_insensitively(
    db_conn: psycopg.Connection,
) -> None:
    """Verify duplicate emails (including case differences) raise EmailAlreadyExistsError."""
    email = _unique_email()
    register_customer(db_conn, email=email, password="PasswordOne1")

    with pytest.raises(EmailAlreadyExistsError):
        register_customer(
            db_conn,
            email=email.upper(),
            password="PasswordTwo2",
        )


def test_authenticate_user_success_and_invalid_credentials(
    db_conn: psycopg.Connection,
) -> None:
    """Verify valid credentials return a valid token while bad password or email fails."""
    email = _unique_email()
    password = "CorrectHorseBatteryStaple99"
    created = register_customer(db_conn, email=email, password=password)

    user, token, ttl = authenticate_user(db_conn, email=email, password=password)
    payload = decode_access_token(token)

    assert user["id"] == created["id"]
    assert user["email"] == email
    assert user["role"] == UserRole.CUSTOMER.value
    assert ttl > 0
    assert payload["sub"] == created["id"]
    assert payload["role"] == UserRole.CUSTOMER.value

    with pytest.raises(InvalidCredentialsError):
        authenticate_user(db_conn, email=email, password="WrongPassword00")

    with pytest.raises(InvalidCredentialsError):
        authenticate_user(db_conn, email=_unique_email(), password=password)


def test_decode_access_token_rejects_expired_token() -> None:
    """Verify expired bearer tokens are rejected."""
    expired_token = create_access_token(user_id=42, role=UserRole.CUSTOMER.value, ttl_seconds=-10)

    with pytest.raises(ValueError, match="expired"):
        decode_access_token(expired_token)


def test_require_roles_enforces_customer_vs_admin_403(
    db_conn: psycopg.Connection,
) -> None:
    """Verify CUSTOMER gets 403 on ADMIN route while ADMIN succeeds, and vice versa."""
    customer = register_customer(
        db_conn,
        email=_unique_email(),
        password="CustomerPassword123",
    )

    admin_email = _unique_email()
    with db_conn.cursor(row_factory=dict_row) as cur:
        admin_row = cur.execute(
            """
            INSERT INTO users (email, password_hash, role)
            VALUES (%s, 'pbkdf2_sha256$310000$c2FsdA==$ZGlnaWVzdA==', %s)
            RETURNING id, email, role
            """,
            (admin_email, UserRole.ADMIN.value),
        ).fetchone()
    assert admin_row is not None

    customer_token = create_access_token(
        user_id=customer["id"],
        role=UserRole.CUSTOMER.value,
    )
    admin_token = create_access_token(
        user_id=admin_row["id"],
        role=UserRole.ADMIN.value,
    )

    app = FastAPI()

    @app.get("/admin-only")
    def admin_only(current_user: AuthenticatedUser = Depends(require_admin)) -> dict:
        return {"id": current_user.id, "role": current_user.role}

    @app.get("/customer-only")
    def customer_only(current_user: AuthenticatedUser = Depends(require_customer)) -> dict:
        return {"id": current_user.id, "role": current_user.role}

    def _override_get_db():
        yield db_conn

    app.dependency_overrides[get_db] = _override_get_db

    client = TestClient(app)

    # CUSTOMER cannot access ADMIN-only endpoint -> 403
    res_cust_on_admin = client.get(
        "/admin-only",
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert res_cust_on_admin.status_code == 403

    # ADMIN can access ADMIN-only endpoint -> 200
    res_admin_on_admin = client.get(
        "/admin-only",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res_admin_on_admin.status_code == 200
    assert res_admin_on_admin.json() == {
        "id": admin_row["id"],
        "role": UserRole.ADMIN.value,
    }

    # ADMIN cannot access CUSTOMER-only endpoint -> 403
    res_admin_on_customer = client.get(
        "/customer-only",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res_admin_on_customer.status_code == 403

    # CUSTOMER can access CUSTOMER-only endpoint -> 200
    res_cust_on_customer = client.get(
        "/customer-only",
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert res_cust_on_customer.status_code == 200
    assert res_cust_on_customer.json() == {
        "id": customer["id"],
        "role": UserRole.CUSTOMER.value,
    }


def test_get_current_user_reflects_live_role_change_in_db(
    db_conn: psycopg.Connection,
) -> None:
    """Verify get_current_user reads current role from PostgreSQL rather than stale token claims."""
    user = register_customer(
        db_conn,
        email=_unique_email(),
        password="PasswordChangeCheck1",
    )
    token = create_access_token(user_id=user["id"], role=UserRole.CUSTOMER.value)

    app = FastAPI()

    @app.get("/me")
    def read_me(current_user: AuthenticatedUser = Depends(get_current_user)) -> dict:
        return {"id": current_user.id, "role": current_user.role}

    def _override_get_db():
        yield db_conn

    app.dependency_overrides[get_db] = _override_get_db
    client = TestClient(app)

    assert client.get("/me", headers={"Authorization": f"Bearer {token}"}).json()["role"] == "CUSTOMER"

    with db_conn.cursor() as cur:
        cur.execute(
            "UPDATE users SET role = %s WHERE id = %s",
            (UserRole.ADMIN.value, user["id"]),
        )

    assert client.get("/me", headers={"Authorization": f"Bearer {token}"}).json()["role"] == "ADMIN"