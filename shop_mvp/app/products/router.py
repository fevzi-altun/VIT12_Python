from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
import psycopg
from psycopg import errors as pg_errors

from app.auth.dependencies import get_current_user, require_admin
from app.auth.schemas import AuthenticatedUser, UserRole
from app.db import get_db
from app.products.schemas import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)
from app.products.service import create_product, list_products, update_product


router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def post_product(
    payload: ProductCreate,
    _admin: AuthenticatedUser = Depends(require_admin),
    conn: psycopg.Connection = Depends(get_db),
) -> ProductResponse:
    try:
        row = create_product(conn, payload)
    except pg_errors.UniqueViolation as exc:
        conn.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Product with sku '{payload.sku.strip()}' already exists.",
        ) from exc
    return ProductResponse(**row)