from __future__ import annotations
from app.db import get_db
from app.main import app
from collections.abc import Iterator
from collections.abc import Generator
import os
import psycopg
from psycopg.rows import DictRow, dict_row
import pytest

from fastapi.testclient import TestClient




def _database_url() -> str:
    return os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/shop_mvp_test",
    )


@pytest.fixture
def db_conn() -> Iterator[psycopg.Connection[DictRow]]:
    """Open a PostgreSQL connection per test and roll back changes at teardown."""
    conn = psycopg.connect(_database_url(), row_factory=dict_row, autocommit=False)
    try:
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def client(db_conn: psycopg.Connection) -> Generator[TestClient, None, None]:
    def _override_get_db() -> Generator[psycopg.Connection, None, None]:
        yield db_conn

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()