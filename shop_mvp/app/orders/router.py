from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
import psycopg

from app.auth.dependencies import require_any_authenticated
from app.auth.dependencies import get_current_user
from app.auth.schemas import AuthenticatedUser
from app.db import get_db

from app.orders.schemas import (
    CreateOrderRequest, 
    OrderResponse,
    OrderListResponse,
)
from app.orders.service import (
    InsufficientStockError,
    OrderError,
    OrderItemInput,
    ProductNotFoundError,
    create_order,
    list_orders,
)

router = APIRouter(prefix="/orders", tags=["orders"])

@router.get(
    "",
    response_model=OrderListResponse,
    status_code=status.HTTP_200_OK,
)
def get_orders(
    current_user: AuthenticatedUser = Depends(get_current_user),
    conn: psycopg.Connection = Depends(get_db),
) -> OrderListResponse:
    rows = list_orders(conn, current_user)
    return OrderListResponse(orders=rows)
router = APIRouter(prefix="/orders", tags=["orders"])


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order_endpoint(
    payload: CreateOrderRequest,
    current_user: AuthenticatedUser = Depends(require_any_authenticated),
    conn: psycopg.Connection = Depends(get_db),
) -> OrderResponse:
    """Create a new order for the authenticated user inside an atomic transaction."""
    service_items = [
        OrderItemInput(product_id=item.product_id, quantity=item.quantity)
        for item in payload.items
    ]

    try:
        order = create_order(
            conn,
            user_id=current_user.id,
            items=service_items,
        )
    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except InsufficientStockError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except OrderError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return OrderResponse.model_validate(order)