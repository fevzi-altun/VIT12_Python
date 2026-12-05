from __future__ import annotations

from dataclasses import dataclass
import json
import psycopg
from psycopg.rows import dict_row


class OrderError(Exception):
    """Base exception for order domain and validation errors."""


class ProductNotFoundError(OrderError):
    """Raised when a product does not exist or is inactive."""


class InsufficientStockError(OrderError):
    """Raised when available stock is lower than the requested quantity."""


@dataclass(frozen=True)
class OrderItemInput:
    """Input payload for a single line item in an order request."""

    product_id: int
    quantity: int


def create_order(
    conn: psycopg.Connection,
    user_id: int,
    items: list[OrderItemInput],
) -> dict:
    """Create an order atomically with row-level stock locking, price snapshots, and audit logging."""
    if not items:
        raise OrderError("Order must contain at least one item.")

    # Merge duplicate product IDs and lock rows in deterministic ID order to avoid deadlocks.
    merged_quantities: dict[int, int] = {}
    for item in items:
        if item.quantity <= 0:
            raise OrderError("Item quantity must be greater than zero.")
        merged_quantities[item.product_id] = (
            merged_quantities.get(item.product_id, 0) + item.quantity
        )

    sorted_product_ids = sorted(merged_quantities.keys())

    with conn.transaction():
        cur = conn.cursor(row_factory=dict_row)

        products = cur.execute(
            """
            SELECT id, sku, name, price_cents, stock_quantity, is_active
            FROM products
            WHERE id = ANY(%s)
            ORDER BY id
            FOR UPDATE
            """,
            (sorted_product_ids,),
        ).fetchall()

        products_by_id = {row["id"]: row for row in products}

        total_cents = 0
        prepared_items: list[tuple[int, int, int, int]] = []

        for product_id in sorted_product_ids:
            requested_qty = merged_quantities[product_id]
            product = products_by_id.get(product_id)

            if product is None or not product["is_active"]:
                raise ProductNotFoundError(
                    f"Product not found or inactive: id={product_id}"
                )

            if product["stock_quantity"] < requested_qty:
                raise InsufficientStockError(
                    f"Insufficient stock for SKU '{product['sku']}': "
                    f"requested={requested_qty}, available={product['stock_quantity']}"
                )

            unit_price_cents = product["price_cents"]
            line_total_cents = unit_price_cents * requested_qty
            total_cents += line_total_cents

            prepared_items.append(
                (product_id, requested_qty, unit_price_cents, line_total_cents)
            )

        order_row = cur.execute(
            """
            INSERT INTO orders (user_id, status, total_cents)
            VALUES (%s, 'CREATED', %s)
            RETURNING id, user_id, status, total_cents, created_at
            """,
            (user_id, total_cents),
        ).fetchone()

        if order_row is None:
            raise OrderError("Failed to create order record.")

        order_id = order_row["id"]

        for product_id, qty, unit_price, line_total in prepared_items:
            cur.execute(
                """
                INSERT INTO order_items (
                    order_id, product_id, quantity, unit_price_cents, line_total_cents
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (order_id, product_id, qty, unit_price, line_total),
            )

            cur.execute(
                """
                UPDATE products
                SET stock_quantity = stock_quantity - %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (qty, product_id),
            )

        audit_details = json.dumps(
            {
                "order_id": order_id,
                "total_cents": total_cents,
                "items": [
                    {
                        "product_id": p_id,
                        "quantity": qty,
                        "unit_price_cents": u_price,
                        "line_total_cents": l_total,
                    }
                    for p_id, qty, u_price, l_total in prepared_items
                ],
            }
        )

        cur.execute(
            """
            INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
            VALUES (%s, 'ORDER_CREATED', 'order', %s, %s::jsonb)
            """,
            (user_id, str(order_id), audit_details),
        )

        return dict(order_row)