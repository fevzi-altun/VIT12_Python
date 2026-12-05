from __future__ import annotations

import uuid
from fastapi.testclient import TestClient
import psycopg

from app.auth.security import create_access_token, hash_password


def _auth_header(user_id: int, role: str) -> dict[str, str]:
    token = create_access_token(user_id=user_id, role=role)
    return {"Authorization": f"Bearer {token}"}


def _insert_user(
    conn: psycopg.Connection,
    *,
    email: str,
    role: str = "CUSTOMER",
    password: str = "StrongPass123!",
) -> dict:
    with conn.cursor() as cur:
        row = cur.execute(
            """
            INSERT INTO users (email, password_hash, role)
            VALUES (%s, %s, %s)
            RETURNING id, email, role
            """,
            (email, hash_password(password), role),
        ).fetchone()
    assert row is not None
    return dict(row)


def _insert_order(
    conn: psycopg.Connection,
    *,
    user_id: int,
    total_cents: int,
) -> dict:
    with conn.cursor() as cur:
        row = cur.execute(
            """
            INSERT INTO orders (user_id, total_cents)
            VALUES (%s, %s)
            RETURNING id, user_id, total_cents, created_at
            """,
            (user_id, total_cents),
        ).fetchone()
    assert row is not None
    return dict(row)


def test_get_orders_requires_authentication_401(client: TestClient) -> None:
    response = client.get("/orders")
    assert response.status_code == 401
    assert response.headers.get("www-authenticate", "").lower().startswith("bearer")


def test_get_orders_customer_sees_only_own_orders(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    tag = uuid.uuid4().hex[:8]
    customer_a = _insert_user(
        db_conn,
        email=f"cust_a_{tag}@example.com",
        role="CUSTOMER",
    )
    customer_b = _insert_user(
        db_conn,
        email=f"cust_b_{tag}@example.com",
        role="CUSTOMER",
    )

    order_a1 = _insert_order(db_conn, user_id=int(customer_a["id"]), total_cents=1500)
    order_a2 = _insert_order(db_conn, user_id=int(customer_a["id"]), total_cents=3200)
    _insert_order(db_conn, user_id=int(customer_b["id"]), total_cents=9900)

    headers = _auth_header(user_id=int(customer_a["id"]), role="CUSTOMER")
    response = client.get("/orders", headers=headers)

    assert response.status_code == 200
    body = response.json()
    orders = body["orders"] if isinstance(body, dict) and "orders" in body else body

    returned_ids = {item["id"] for item in orders}
    assert returned_ids == {int(order_a1["id"]), int(order_a2["id"])}
    assert all(item["user_id"] == int(customer_a["id"]) for item in orders)


def test_get_orders_admin_sees_all_orders(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    tag = uuid.uuid4().hex[:8]
    customer_a = _insert_user(
        db_conn,
        email=f"admin_view_a_{tag}@example.com",
        role="CUSTOMER",
    )
    customer_b = _insert_user(
        db_conn,
        email=f"admin_view_b_{tag}@example.com",
        role="CUSTOMER",
    )
    admin_user = _insert_user(
        db_conn,
        email=f"admin_{tag}@example.com",
        role="ADMIN",
    )

    order_a = _insert_order(db_conn, user_id=int(customer_a["id"]), total_cents=2100)
    order_b = _insert_order(db_conn, user_id=int(customer_b["id"]), total_cents=4500)

    headers = _auth_header(user_id=int(admin_user["id"]), role="ADMIN")
    response = client.get("/orders", headers=headers)

    assert response.status_code == 200
    body = response.json()
    orders = body["orders"] if isinstance(body, dict) and "orders" in body else body

    returned_ids = {item["id"] for item in orders}
    assert {int(order_a["id"]), int(order_b["id"])}.issubset(returned_ids)