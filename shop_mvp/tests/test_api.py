from __future__ import annotations

from uuid import uuid4
from fastapi.testclient import TestClient
from collections.abc import Iterator
import pytest
import psycopg
from psycopg.rows import dict_row

from app.db import get_db
from app.main import app


@pytest.fixture(autouse=True)
def _configure_auth_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    """Provide a deterministic HMAC secret for token signing during API tests."""
    monkeypatch.setenv("AUTH_SECRET_KEY", "test-secret-key-at-least-32-chars-long!!")


@pytest.fixture
def client(db_conn: psycopg.Connection) -> Iterator[TestClient]:
    """Return a TestClient bound to the per-test PostgreSQL transaction."""

    def _override_get_db():
        yield db_conn

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def _unique_email() -> str:
    return f"api_{uuid4().hex[:10]}@example.com"


def _insert_product(
    conn: psycopg.Connection,
    *,
    price_cents: int = 2500,
    stock_quantity: int = 10,
    is_active: bool = True,
) -> dict:
    """Insert a test product directly into PostgreSQL and return its row."""
    sku = f"SKU-{uuid4().hex[:8].upper()}"
    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            """
            INSERT INTO products (sku, name, price_cents, stock_quantity, is_active)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, sku, name, price_cents, stock_quantity, is_active
            """,
            (sku, f"Product {sku}", price_cents, stock_quantity, is_active),
        ).fetchone()
    assert row is not None
    return dict(row)


def test_register_and_login_flow(client: TestClient) -> None:
    """Verify registration returns 201 and login returns a bearer token."""
    email = _unique_email()
    password = "StrongPassword123!"

    register_res = client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )
    assert register_res.status_code == 201
    registered = register_res.json()
    assert registered["email"] == email
    assert registered["role"] == "CUSTOMER"
    assert isinstance(registered["id"], int)

    login_res = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert token_data["token_type"] == "bearer"
    assert isinstance(token_data["access_token"], str)
    assert token_data["expires_in_seconds"] > 0


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    """Verify registering an already-registered email returns 409 Conflict."""
    email = _unique_email()
    payload = {"email": email, "password": "StrongPassword123!"}

    first_res = client.post("/auth/register", json=payload)
    assert first_res.status_code == 201

    duplicate_res = client.post(
        "/auth/register",
        json={"email": email.upper(), "password": "AnotherPassword123!"},
    )
    assert duplicate_res.status_code == 409


def test_login_invalid_credentials_returns_401(client: TestClient) -> None:
    """Verify wrong password or unknown email returns 401 Unauthorized."""
    email = _unique_email()
    password = "CorrectPassword123!"

    reg_res = client.post("/auth/register", json={"email": email, "password": password})
    assert reg_res.status_code == 201

    bad_pass_res = client.post(
        "/auth/login",
        json={"email": email, "password": "WrongPassword999!"},
    )
    assert bad_pass_res.status_code == 401
    assert bad_pass_res.headers.get("www-authenticate", "").lower().startswith("bearer")

    unknown_user_res = client.post(
        "/auth/login",
        json={"email": _unique_email(), "password": password},
    )
    assert unknown_user_res.status_code == 401


def test_post_orders_requires_authentication_401(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    """Verify POST /orders without a bearer token returns 401 Unauthorized."""
    product = _insert_product(db_conn, price_cents=1500, stock_quantity=5)

    res = client.post(
        "/orders",
        json={"items": [{"product_id": product["id"], "quantity": 1}]},
    )
    assert res.status_code == 401


def test_post_orders_success_404_and_409(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    """Verify POST /orders creates an order (201), rejects missing/inactive products (404), and rejects excess stock (409)."""
    email = _unique_email()
    password = "StrongPassword123!"
    assert client.post("/auth/register", json={"email": email, "password": password}).status_code == 201

    login_res = client.post("/auth/login", json={"email": email, "password": password})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    in_stock_product = _insert_product(db_conn, price_cents=2000, stock_quantity=3, is_active=True)
    inactive_product = _insert_product(db_conn, price_cents=1000, stock_quantity=5, is_active=False)

    # 201 Created: valid product and quantity within stock
    ok_res = client.post(
        "/orders",
        headers=headers,
        json={"items": [{"product_id": in_stock_product["id"], "quantity": 2}]},
    )
    assert ok_res.status_code == 201
    created_order = ok_res.json()
    assert created_order["status"] == "CREATED"
    assert created_order["total_cents"] == 4000
    assert isinstance(created_order["id"], int)

    # 409 Conflict: remaining stock is 1, requesting 2 exceeds stock
    conflict_res = client.post(
        "/orders",
        headers=headers,
        json={"items": [{"product_id": in_stock_product["id"], "quantity": 2}]},
    )
    assert conflict_res.status_code == 409

    # 404 Not Found: inactive product or non-existent product ID
    inactive_res = client.post(
        "/orders",
        headers=headers,
        json={"items": [{"product_id": inactive_product["id"], "quantity": 1}]},
    )
    assert inactive_res.status_code == 404

    missing_res = client.post(
        "/orders",
        headers=headers,
        json={"items": [{"product_id": 999_999_999, "quantity": 1}]},
    )
    assert missing_res.status_code == 404