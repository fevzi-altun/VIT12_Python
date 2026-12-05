from __future__ import annotations

import psycopg
from psycopg.rows import dict_row

from app.products.schemas import ProductCreate, ProductUpdate


def list_products(
    conn: psycopg.Connection,
    *,
    include_inactive: bool = False,
) -> list[dict]:
    """Return products ordered by id; restrict to active rows by default."""
    with conn.cursor(row_factory=dict_row) as cur:
        if include_inactive:
            rows = cur.execute(
                """
                SELECT id, sku, name, price_cents, stock_qty, is_active
                FROM products
                ORDER BY id ASC
                """
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT id, sku, name, price_cents, stock_qty, is_active
                FROM products
                WHERE is_active = TRUE
                ORDER BY id ASC
                """
            ).fetchall()
    return [dict(row) for row in rows]


def create_product(
    conn: psycopg.Connection,
    payload: ProductCreate,
) -> dict:
    """Insert a new product row and return it."""
    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            """
            INSERT INTO products (sku, name, price_cents, stock_qty, is_active)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, sku, name, price_cents, stock_qty, is_active
            """,
            (
                payload.sku.strip(),
                payload.name.strip(),
                payload.price_cents,
                payload.stock_qty,
                payload.is_active,
            ),
        ).fetchone()
    assert row is not None
    return dict(row)


def update_product(
    conn: psycopg.Connection,
    product_id: int,
    payload: ProductUpdate,
) -> dict | None:
    """Update provided fields on a product; return None if not found."""
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        with conn.cursor(row_factory=dict_row) as cur:
            row = cur.execute(
                """
                SELECT id, sku, name, price_cents, stock_qty, is_active
                FROM products
                WHERE id = %s
                """,
                (product_id,),
            ).fetchone()
        return dict(row) if row is not None else None

    assignments: list[str] = []
    params: list[object] = []

    for field in ("name", "price_cents", "stock_qty", "is_active"):
        if field in updates:
            val = updates[field]
            if field == "name" and isinstance(val, str):
                val = val.strip()
            assignments.append(f"{field} = %s")
            params.append(val)

    params.append(product_id)

    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            f"""
            UPDATE products
            SET {", ".join(assignments)}
            WHERE id = %s
            RETURNING id, sku, name, price_cents, stock_qty, is_active
            """,
            params,
        ).fetchone()

    return dict(row) if row is not None else None