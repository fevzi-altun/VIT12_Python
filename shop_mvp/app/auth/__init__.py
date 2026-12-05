from app.auth.dependencies import (
    get_current_user,
    require_admin,
    require_any_authenticated,
    require_customer,
    require_roles,
)
from app.auth.schemas import (
    AuthenticatedUser,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
    UserRole,
)
from app.auth.service import (
    AuthError,
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    authenticate_user,
    register_customer,
)

__all__ = [
    "AuthError",
    "AuthenticatedUser",
    "EmailAlreadyExistsError",
    "InvalidCredentialsError",
    "LoginRequest",
    "RegisterRequest",
    "TokenResponse",
    "UserResponse",
    "UserRole",
    "authenticate_user",
    "get_current_user",
    "require_admin",
    "require_any_authenticated",
    "require_customer",
    "require_roles",
]