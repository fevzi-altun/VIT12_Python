from __future__ import annotations

from dataclasses import dataclass
import json
import psycopg
from psycopg.rows import dict_row

from app.auth.schemas import AuthenticatedUser, UserRole


def list_orders(
    conn: psycopg.Connection,
    current_user: AuthenticatedUser,
) -> list[dict]:
    """Return all orders for ADMIN or only orders owned by a CUSTOMER."""
    with conn.cursor(row_factory=dict_row) as cur:
        if current_user.role == UserRole.ADMIN:
            rows = cur.execute(
                """
                SELECT id, user_id, total_cents, created_at
                FROM orders
                ORDER BY id DESC
                """
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT id, user_id, total_cents, created_at
                FROM orders
                WHERE user_id = %s
                ORDER BY id DESC
                """,
                (current_user.id,),
            ).fetchall()

    return [dict(row) for row in rows]

class OrderError(Exception):
    """Base exception for all order-related domain and input validation errors."""


class ProductNotFoundError(OrderError):
    """Raised when a requested product does not exist in the catalog or is marked inactive."""


class InsufficientStockError(OrderError):
    """Raised when a product does not have enough available stock to fulfill the request."""


@dataclass(frozen=True)
class OrderItemInput:
    """Immutable value object representing a single product and quantity in an order request."""

    product_id: int
    quantity: int


def create_order(
    conn: psycopg.Connection,
    user_id: int,
    items: list[OrderItemInput],
) -> dict:
    """Create a new order inside a single atomic PostgreSQL transaction.

    Responsibilities:
    1. Validate that the order is non-empty and every item quantity is positive.
    2. Merge duplicate product IDs so each product is evaluated and locked once.
    3. Lock matching product rows in ascending ID order (`FOR UPDATE`) to prevent
       race conditions on stock and avoid deadlocks across concurrent orders.
    4. Verify each product is active and has sufficient stock, then snapshot the
       current database price (`unit_price_cents`) for each line item.
    5. Insert the order and order items, decrement product stock, and write an
       audit log entry; roll back everything if any step raises an error.
    """
    # Reject empty order payloads early before opening a database transaction.
    if not items:
        raise OrderError("Order must contain at least one item.")

    # Aggregate quantities per product_id and validate positive item counts.
    merged_quantities: dict[int, int] = {}
    for item in items:
        if item.quantity <= 0:
            raise OrderError("Item quantity must be greater than zero.")
        merged_quantities[item.product_id] = (
            merged_quantities.get(item.product_id, 0) + item.quantity
        )

    # Sort product IDs so concurrent transactions always acquire row locks in the same order.
    sorted_product_ids = sorted(merged_quantities.keys())

    # Execute all reads, stock checks, writes, and audit logging atomically.
    with conn.transaction():
        cur = conn.cursor(row_factory=dict_row)

        # Lock target product rows until commit/rollback so concurrent orders cannot oversell.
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

        # Validate availability and stock for every requested product and compute price snapshots.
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

            # Use the current authoritative price from the database, never client-supplied prices.
            unit_price_cents = product["price_cents"]
            line_total_cents = unit_price_cents * requested_qty
            total_cents += line_total_cents

            prepared_items.append(
                (product_id, requested_qty, unit_price_cents, line_total_cents)
            )

        # Create the parent order record with initial 'CREATED' status and computed total.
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

        # Persist immutable line-item price snapshots and deduct stock from each product.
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

        # Build structured JSON payload capturing the order summary and item snapshots.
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

        # Record the order creation event in audit_logs within the same transaction.
        cur.execute(
            """
            INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
            VALUES (%s, 'ORDER_CREATED', 'order', %s, %s::jsonb)
            """,
            (user_id, str(order_id), audit_details),
        )

        return dict(order_row)