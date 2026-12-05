from __future__ import annotations

from uuid import uuid4
import pytest
import psycopg
from psycopg.rows import dict_row

from app.orders.service import (
    InsufficientStockError,
    OrderError,
    OrderItemInput,
    ProductNotFoundError,
    create_order,
)


def _insert_user(conn: psycopg.Connection, role: str = "CUSTOMER") -> int:
    """Insert a test user and return its ID."""
    email = f"user_{uuid4().hex[:8]}@example.com"
    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            """
            INSERT INTO users (email, password_hash, role)
            VALUES (%s, 'hashed_secret', %s)
            RETURNING id
            """,
            (email, role),
        ).fetchone()
    assert row is not None
    return row["id"]


def _insert_product(
    conn: psycopg.Connection,
    *,
    price_cents: int = 2500,
    stock_quantity: int = 10,
    is_active: bool = True,
) -> dict:
    """Insert a test product and return its record."""
    sku = f"SKU-{uuid4().hex[:8].upper()}"
    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            """
            INSERT INTO products (sku, name, price_cents, stock_quantity, is_active)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, sku, name, price_cents, stock_quantity, is_active
            """,
            (sku, f"Test Product {sku}", price_cents, stock_quantity, is_active),
        ).fetchone()
    assert row is not None
    return dict(row)


def test_create_order_success_deducts_stock_and_writes_audit_log(
    db_conn: psycopg.Connection,
) -> None:
    """Verify order creation calculates total, snapshots price, deducts stock, and logs audit event."""
    user_id = _insert_user(db_conn)
    product_a = _insert_product(db_conn, price_cents=1500, stock_quantity=10)
    product_b = _insert_product(db_conn, price_cents=3000, stock_quantity=5)

    order = create_order(
        db_conn,
        user_id=user_id,
        items=[
            OrderItemInput(product_id=product_a["id"], quantity=2),
            OrderItemInput(product_id=product_b["id"], quantity=1),
        ],
    )

    assert order["user_id"] == user_id
    assert order["status"] == "CREATED"
    assert order["total_cents"] == 6000

    with db_conn.cursor(row_factory=dict_row) as cur:
        updated_a = cur.execute(
            "SELECT stock_quantity FROM products WHERE id = %s",
            (product_a["id"],),
        ).fetchone()
        updated_b = cur.execute(
            "SELECT stock_quantity FROM products WHERE id = %s",
            (product_b["id"],),
        ).fetchone()

        items = cur.execute(
            """
            SELECT product_id, quantity, unit_price_cents, line_total_cents
            FROM order_items
            WHERE order_id = %s
            ORDER BY product_id
            """,
            (order["id"],),
        ).fetchall()

        audit = cur.execute(
            """
            SELECT actor_user_id, action, entity_type, entity_id, details
            FROM audit_logs
            WHERE entity_type = 'order' AND entity_id = %s
            """,
            (str(order["id"]),),
        ).fetchone()

    assert updated_a is not None and updated_a["stock_quantity"] == 8
    assert updated_b is not None and updated_b["stock_quantity"] == 4
    assert len(items) == 2
    assert items[0]["unit_price_cents"] == 1500
    assert items[0]["line_total_cents"] == 3000
    assert items[1]["unit_price_cents"] == 3000
    assert items[1]["line_total_cents"] == 3000
    assert audit is not None
    assert audit["action"] == "ORDER_CREATED"
    assert audit["actor_user_id"] == user_id


def test_create_order_merges_duplicate_product_items(
    db_conn: psycopg.Connection,
) -> None:
    """Verify duplicate product IDs in the request are summed before stock check and locking."""
    user_id = _insert_user(db_conn)
    product = _insert_product(db_conn, price_cents=1200, stock_quantity=6)

    order = create_order(
        db_conn,
        user_id=user_id,
        items=[
            OrderItemInput(product_id=product["id"], quantity=2),
            OrderItemInput(product_id=product["id"], quantity=3),
        ],
    )

    assert order["total_cents"] == 6000

    with db_conn.cursor(row_factory=dict_row) as cur:
        updated = cur.execute(
            "SELECT stock_quantity FROM products WHERE id = %s",
            (product["id"],),
        ).fetchone()

    assert updated is not None and updated["stock_quantity"] == 1


def test_create_order_insufficient_stock_rolls_back_everything(
    db_conn: psycopg.Connection,
) -> None:
    """Verify insufficient stock raises InsufficientStockError and leaves stock and orders unchanged."""
    user_id = _insert_user(db_conn)
    product = _insert_product(db_conn, price_cents=2000, stock_quantity=2)

    with pytest.raises(InsufficientStockError):
        create_order(
            db_conn,
            user_id=user_id,
            items=[OrderItemInput(product_id=product["id"], quantity=3)],
        )

    with db_conn.cursor(row_factory=dict_row) as cur:
        current_product = cur.execute(
            "SELECT stock_quantity FROM products WHERE id = %s",
            (product["id"],),
        ).fetchone()
        order_count = cur.execute(
            "SELECT COUNT(*) AS cnt FROM orders WHERE user_id = %s",
            (user_id,),
        ).fetchone()

    assert current_product is not None and current_product["stock_quantity"] == 2
    assert order_count is not None and order_count["cnt"] == 0


def test_create_order_inactive_or_missing_product_raises_not_found(
    db_conn: psycopg.Connection,
) -> None:
    """Verify inactive or non-existent product IDs raise ProductNotFoundError."""
    user_id = _insert_user(db_conn)
    inactive_product = _insert_product(
        db_conn, price_cents=1000, stock_quantity=5, is_active=False
    )

    with pytest.raises(ProductNotFoundError):
        create_order(
            db_conn,
            user_id=user_id,
            items=[OrderItemInput(product_id=inactive_product["id"], quantity=1)],
        )

    with pytest.raises(ProductNotFoundError):
        create_order(
            db_conn,
            user_id=user_id,
            items=[OrderItemInput(product_id=999_999_999, quantity=1)],
        )


@pytest.mark.parametrize("bad_quantity", [0, -1, -5])
def test_create_order_rejects_non_positive_quantity(
    db_conn: psycopg.Connection,
    bad_quantity: int,
) -> None:
    """Verify zero or negative item quantities are rejected before DB writes."""
    user_id = _insert_user(db_conn)
    product = _insert_product(db_conn, price_cents=1000, stock_quantity=10)

    with pytest.raises(OrderError):
        create_order(
            db_conn,
            user_id=user_id,
            items=[OrderItemInput(product_id=product["id"], quantity=bad_quantity)],
        )


def test_create_order_rejects_empty_items_list(db_conn: psycopg.Connection) -> None:
    """Verify an empty item list raises OrderError."""
    user_id = _insert_user(db_conn)

    with pytest.raises(OrderError):
        create_order(db_conn, user_id=user_id, items=[])