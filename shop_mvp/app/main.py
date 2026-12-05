from __future__ import annotations

from fastapi import FastAPI

from app.auth.router import router as auth_router
from app.orders.router import router as orders_router

app = FastAPI(title="Shop MVP API", version="0.1.0")

app.include_router(auth_router)
app.include_router(orders_router)