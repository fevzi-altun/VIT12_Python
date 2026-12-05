from __future__ import annotations

from collections.abc import Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import psycopg
from psycopg.rows import dict_row

from app.auth.schemas import AuthenticatedUser, UserRole
from app.auth.security import TokenError, TokenPayload, decode_access_token
from app.db import get_db


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    conn: psycopg.Connection = Depends(get_db),
) -> AuthenticatedUser:
    """Resolve and validate the bearer token against the database user record."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload: TokenPayload = decode_access_token(token)
        user_id: int = int(payload.sub)
    except (TokenError, ValueError, TypeError) as exc:
        raise credentials_exception from exc

    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            """
            SELECT id, email, role
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        ).fetchone()

    if row is None:
        raise credentials_exception

    return AuthenticatedUser(
        id=int(row["id"]),
        email=str(row["email"]),
        role=UserRole(str(row["role"])),
    )


def require_admin(
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    """Ensure the authenticated user has ADMIN privileges."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required.",
        )
    return current_user


def require_roles(*allowed_roles: UserRole) -> Callable[[AuthenticatedUser], AuthenticatedUser]:
    """Dependency factory enforcing that the caller holds one of ``allowed_roles``."""
    allowed_set = set(allowed_roles)

    def _role_guard(current_user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if current_user.role not in allowed_set:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this resource.",
            )
        return current_user

    return _role_guard


require_customer = require_roles(UserRole.CUSTOMER)
require_admin = require_roles(UserRole.ADMIN)
require_any_authenticated = require_roles(UserRole.CUSTOMER, UserRole.ADMIN)
