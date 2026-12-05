from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
import psycopg

from app.auth.dependencies import get_current_user, require_admin

from app.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.auth.schemas import AuthenticatedUser, UserRole

from app.auth.service import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    authenticate_user,
    register_customer,
)
from app.db import get_db

from app.products.schemas import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)
from app.products.service import create_product, list_products, update_product

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    conn: psycopg.Connection = Depends(get_db),
) -> UserResponse:
    """Register a new customer account."""
    try:
        user = register_customer(
            conn,
            email=payload.email,
            password=payload.password,
        )
    except EmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    conn: psycopg.Connection = Depends(get_db),
) -> TokenResponse:
    """Authenticate credentials and issue a signed bearer token."""
    try:
        _, token, expires_in = authenticate_user(
            conn,
            email=payload.email,
            password=payload.password,
        )
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenResponse(
        access_token=token,
        expires_in_seconds=expires_in,
    )


router = APIRouter(prefix="/products", tags=["products"])


@router.get(
    "",
    response_model=ProductListResponse,
    status_code=status.HTTP_200_OK,
)
def get_products(
    include_inactive: bool = Query(default=False),
    current_user: AuthenticatedUser | None = Depends(get_current_user),
    conn: psycopg.Connection = Depends(get_db),
) -> ProductListResponse:
    if include_inactive and (current_user is None or current_user.role != UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required to view inactive products.",
        )
    rows = list_products(conn, include_inactive=include_inactive)
    return ProductListResponse(products=rows)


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
    row = create_product(conn, payload)
    return ProductResponse(**row)


@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
)
def patch_product(
    product_id: int,
    payload: ProductUpdate,
    _admin: AuthenticatedUser = Depends(require_admin),
    conn: psycopg.Connection = Depends(get_db),
) -> ProductResponse:
    row = update_product(conn, product_id, payload)
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )
    return ProductResponse(**row)