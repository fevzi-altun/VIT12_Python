from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRole(StrEnum):
    """Supported application roles matching the PostgreSQL users.role check."""

    CUSTOMER = "CUSTOMER"
    ADMIN = "ADMIN"


class RegisterRequest(BaseModel):
    """Payload for registering a new customer account."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    """Payload for authenticating with email and password."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """Bearer token returned upon successful login or registration."""

    access_token: str
    token_type: str = "bearer"
    expires_in_seconds: int


class UserResponse(BaseModel):
    """Public user representation without password hashes or salts."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: UserRole
    created_at: datetime


class AuthenticatedUser(BaseModel):
    """Verified caller identity attached to authenticated requests."""

    id: int
    email: str
    role: UserRole