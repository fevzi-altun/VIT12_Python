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


def _insert_product(
    conn: psycopg.Connection,
    *,
    sku: str,
    name: str,
    price_cents: int = 1999,
    stock_qty: int = 10,
    is_active: bool = True,
) -> dict:
    with conn.cursor() as cur:
        row = cur.execute(
            """
            INSERT INTO products (sku, name, price_cents, stock_qty, is_active)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, sku, name, price_cents, stock_qty, is_active
            """,
            (sku, name, price_cents, stock_qty, is_active),
        ).fetchone()
    assert row is not None
    return dict(row)


def _extract_products(payload: object) -> list[dict]:
    if isinstance(payload, dict) and "products" in payload:
        items = payload["products"]
        assert isinstance(items, list)
        return items
    assert isinstance(payload, list)
    return payload


def test_post_and_patch_products_forbidden_for_customer_403(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    tag = uuid.uuid4().hex[:8]
    customer = _insert_user(
        db_conn,
        email=f"cust_prod_{tag}@example.com",
        role="CUSTOMER",
    )
    existing = _insert_product(
        db_conn,
        sku=f"SKU-CUST-{tag}",
        name="Existing Item",
        price_cents=1500,
        stock_qty=5,
        is_active=True,
    )
    headers = _auth_header(user_id=int(customer["id"]), role="CUSTOMER")

    create_resp = client.post(
        "/products",
        headers=headers,
        json={
            "sku": f"SKU-NEW-{tag}",
            "name": "Unauthorized Item",
            "price_cents": 2500,
            "stock_qty": 4,
            "is_active": True,
        },
    )
    assert create_resp.status_code == 403

    patch_resp = client.patch(
        f"/products/{int(existing['id'])}",
        headers=headers,
        json={"name": "Blocked Edit"},
    )
    assert patch_resp.status_code == 403


def test_get_products_lists_active_and_admin_can_include_inactive(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    tag = uuid.uuid4().hex[:8]
    customer = _insert_user(
        db_conn,
        email=f"cust_list_{tag}@example.com",
        role="CUSTOMER",
    )
    admin = _insert_user(
        db_conn,
        email=f"admin_list_{tag}@example.com",
        role="ADMIN",
    )

    active_prod = _insert_product(
        db_conn,
        sku=f"SKU-ACT-{tag}",
        name=f"Active {tag}",
        price_cents=3000,
        stock_qty=7,
        is_active=True,
    )
    inactive_prod = _insert_product(
        db_conn,
        sku=f"SKU-INACT-{tag}",
        name=f"Inactive {tag}",
        price_cents=4000,
        stock_qty=0,
        is_active=False,
    )

    cust_headers = _auth_header(user_id=int(customer["id"]), role="CUSTOMER")
    public_resp = client.get("/products", headers=cust_headers)
    assert public_resp.status_code == 200
    public_items = _extract_products(public_resp.json())
    public_ids = {int(item["id"]) for item in public_items}
    assert int(active_prod["id"]) in public_ids
    assert int(inactive_prod["id"]) not in public_ids

    inactive_forbidden = client.get(
        "/products?include_inactive=true",
        headers=cust_headers,
    )
    assert inactive_forbidden.status_code == 403

    admin_headers = _auth_header(user_id=int(admin["id"]), role="ADMIN")
    admin_resp = client.get(
        "/products?include_inactive=true",
        headers=admin_headers,
    )
    assert admin_resp.status_code == 200
    admin_ids = {int(item["id"]) for item in _extract_products(admin_resp.json())}
    assert {int(active_prod["id"]), int(inactive_prod["id"])}.issubset(admin_ids)


def test_admin_create_update_duplicate_sku_409_and_missing_id_404(
    client: TestClient,
    db_conn: psycopg.Connection,
) -> None:
    tag = uuid.uuid4().hex[:8]
    admin = _insert_user(
        db_conn,
        email=f"admin_crud_{tag}@example.com",
        role="ADMIN",
    )
    headers = _auth_header(user_id=int(admin["id"]), role="ADMIN")
    sku = f"SKU-ADMIN-{tag}"

    create_resp = client.post(
        "/products",
        headers=headers,
        json={
            "sku": sku,
            "name": "Mechanical Keyboard",
            "price_cents": 8500,
            "stock_qty": 12,
            "is_active": True,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    product_id = int(created["id"])
    assert created["sku"] == sku
    assert created["price_cents"] == 8500
    assert created["stock_qty"] == 12
    assert created["is_active"] is True

    dup_resp = client.post(
        "/products",
        headers=headers,
        json={
            "sku": sku,
            "name": "Duplicate SKU Keyboard",
            "price_cents": 9000,
            "stock_qty": 5,
            "is_active": True,
        },
    )
    assert dup_resp.status_code == 409

    patch_resp = client.patch(
        f"/products/{product_id}",
        headers=headers,
        json={
            "name": "Mechanical Keyboard Pro",
            "price_cents": 9500,
            "stock_qty": 20,
            "is_active": False,
        },
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["id"] == product_id
    assert updated["name"] == "Mechanical Keyboard Pro"
    assert updated["price_cents"] == 9500
    assert updated["stock_qty"] == 20
    assert updated["is_active"] is False

    missing_resp = client.patch(
        "/products/999999999",
        headers=headers,
        json={"price_cents": 1200},
    )
    assert missing_resp.status_code == 404