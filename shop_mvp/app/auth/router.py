from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
import psycopg

from app.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.auth.service import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    authenticate_user,
    register_customer,
)
from app.db import get_db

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