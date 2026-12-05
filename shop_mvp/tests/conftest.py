from __future__ import annotations

from collections.abc import Iterator
import os
import psycopg
from psycopg.rows import DictRow, dict_row
import pytest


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