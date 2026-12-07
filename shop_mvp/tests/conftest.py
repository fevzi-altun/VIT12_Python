from __future__ import annotations

from collections.abc import Generator
import os

from fastapi.testclient import TestClient
import psycopg
from psycopg.rows import dict_row
import pytest

from app.db import get_db
from app.main import app


def _test_database_url() -> str:
    return os.getenv(
        "TEST_DATABASE_URL",
        os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/shop_mvp_test",
        ),
    )


@pytest.fixture
def db_conn() -> Generator[psycopg.Connection, None, None]:
    conn = psycopg.connect(
        _test_database_url(),
        row_factory=dict_row,
        autocommit=False,
    )
    try:
        yield conn
    finally:
        if not conn.closed:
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