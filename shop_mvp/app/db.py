from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
import os
import psycopg
from psycopg.rows import DictRow, dict_row


class DatabaseConfigurationError(RuntimeError):
    """Raised when required PostgreSQL connection settings are missing or invalid."""


def get_database_url() -> str:
    """Resolve the PostgreSQL connection string from environment variables.

    Checks ``DATABASE_URL`` first, and falls back to assembling a DSN from
    individual ``DB_HOST``, ``DB_PORT``, ``DB_NAME``, ``DB_USER``, and
    ``DB_PASSWORD`` variables if ``DATABASE_URL`` is not set.
    """
    database_url = os.getenv("DATABASE_URL", "").strip()
    if database_url:
        return database_url

    host = os.getenv("DB_HOST", "").strip()
    name = os.getenv("DB_NAME", "").strip()
    user = os.getenv("DB_USER", "").strip()
    password = os.getenv("DB_PASSWORD", "")
    port = os.getenv("DB_PORT", "5432").strip() or "5432"

    if host and name and user:
        return f"postgresql://{user}:{password}@{host}:{port}/{name}"

    raise DatabaseConfigurationError(
        "Missing database configuration. Set DATABASE_URL or DB_HOST, DB_NAME, and DB_USER."
    )


def connect_db(*, autocommit: bool = False) -> psycopg.Connection[DictRow]:
    """Open and return a new psycopg connection configured with dict rows."""
    dsn = get_database_url()
    return psycopg.connect(
        dsn,
        autocommit=autocommit,
        row_factory=dict_row,
    )


@contextmanager
def get_connection(*, autocommit: bool = False) -> Iterator[psycopg.Connection[DictRow]]:
    """Yield a psycopg connection and ensure it closes cleanly on exit.

    Rolls back any uncommitted changes if an exception occurs before closing.
    """
    conn = connect_db(autocommit=autocommit)
    try:
        yield conn
    except Exception:
        if not autocommit:
            conn.rollback()
        raise
    finally:
        conn.close()


def get_db() -> Iterator[psycopg.Connection[DictRow]]:
    """FastAPI dependency that yields a request-scoped database connection."""
    with get_connection() as conn:
        yield conn