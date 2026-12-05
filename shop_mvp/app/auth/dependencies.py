from __future__ import annotations

from collections.abc import Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import psycopg
from psycopg.rows import dict_row

from app.auth.schemas import AuthenticatedUser, UserRole
from app.auth.security import decode_access_token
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
        payload = decode_access_token(token)
        sub = payload.get("sub")
        if not isinstance(sub, int):
            raise credentials_exception
    except ValueError as exc:
        raise credentials_exception from exc

    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute(
            "SELECT id, email, role FROM users WHERE id = %s",
            (sub,),
        ).fetchone()

    if row is None:
        raise credentials_exception

    try:
        role = UserRole(row["role"])
    except ValueError as exc:
        raise credentials_exception from exc

    return AuthenticatedUser(
        id=row["id"],
        email=row["email"],
        role=role,
    )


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