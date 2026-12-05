from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class OrderItemCreateRequest(BaseModel):
    """Single line item requested in an order."""

    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class CreateOrderRequest(BaseModel):
    """Payload for creating a new order."""

    items: list[OrderItemCreateRequest] = Field(min_length=1)


class OrderResponse(BaseModel):
    """Created order summary returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: str
    total_cents: int
    created_at: datetime

class OrderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    total_cents: int
    created_at: datetime


class OrderListResponse(BaseModel):
    orders: list[OrderSummary]