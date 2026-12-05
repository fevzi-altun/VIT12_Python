from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import uuid
import psycopg
from psycopg.rows import dict_row
import pytest

from app.orders.service import InsufficientStockError, create_order


def _database_url() -> str:
    return os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/shop_mvp_test",
    )


def _open_conn() -> psycopg.Connection:
    return psycopg.connect(
        _database_url(),
        row_factory=dict_row,
        autocommit=False,
    )


@pytest.fixture
def seeded_stock_product() -> dict:
    """Create a user and a product with stock_qty=3, cleaning up afterward."""
    unique_tag = uuid.uuid4().hex[:10]
    email = f"buyer_{unique_tag}@example.com"
    sku = f"SKU-{unique_tag}"

    setup_conn = _open_conn()
    try:
        with setup_conn.cursor() as cur:
            user_row = cur.execute(
                """
                INSERT INTO users (email, password_hash, role)
                VALUES (%s, %s, 'CUSTOMER')
                RETURNING id, email, role
                """,
                (email, "pbkdf2_sha256$600000$c2FsdA==$ZGlnZXN0"),
            ).fetchone()
            assert user_row is not None

            product_row = cur.execute(
                """
                INSERT INTO products (sku, name, price_cents, stock_qty, is_active)
                VALUES (%s, %s, %s, %s, TRUE)
                RETURNING id, sku, price_cents, stock_qty
                """,
                (sku, f"Test Item {unique_tag}", 2500, 3),
            ).fetchone()
            assert product_row is not None
        setup_conn.commit()
        return {
            "user_id": int(user_row["id"]),
            "product_id": int(product_row["id"]),
            "price_cents": int(product_row["price_cents"]),
            "initial_stock": int(product_row["stock_qty"]),
        }
    finally:
        setup_conn.close()


def test_create_order_prevents_overselling_under_concurrency(
    seeded_stock_product: dict,
) -> None:
    """8 threads each request qty=1 when stock_qty=3; exact 3 succeed and 5 fail."""
    user_id = seeded_stock_product["user_id"]
    product_id = seeded_stock_product["product_id"]
    unit_price = seeded_stock_product["price_cents"]
    initial_stock = seeded_stock_product["initial_stock"]

    worker_count = 8
    order_qty = 1

    def _attempt_order() -> str:
        conn = _open_conn()
        try:
            order = create_order(
                conn,
                user_id=user_id,
                items=[{"product_id": product_id, "quantity": order_qty}],
            )
            conn.commit()
            assert order["total_cents"] == unit_price * order_qty
            return "created"
        except InsufficientStockError:
            conn.rollback()
            return "out_of_stock"
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    outcomes: list[str] = []
    with ThreadPoolExecutor(max_workers=worker_count) as pool:
        futures = [pool.submit(_attempt_order) for _ in range(worker_count)]
        for future in as_completed(futures):
            outcomes.append(future.result())

    counts = Counter(outcomes)
    assert counts["created"] == initial_stock
    assert counts["out_of_stock"] == worker_count - initial_stock

    verify_conn = _open_conn()
    try:
        with verify_conn.cursor() as cur:
            prod = cur.execute(
                "SELECT stock_qty FROM products WHERE id = %s",
                (product_id,),
            ).fetchone()
            assert prod is not None
            assert int(prod["stock_qty"]) == 0

            orders_count = cur.execute(
                """
                SELECT COUNT(*) AS cnt
                FROM orders
                WHERE user_id = %s
                """,
                (user_id,),
            ).fetchone()
            assert orders_count is not None
            assert int(orders_count["cnt"]) == initial_stock
    finally:
        verify_conn.close()