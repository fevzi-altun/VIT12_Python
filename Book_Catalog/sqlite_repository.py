Python
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from catalog_core import Book


DEFAULT_BOOKS: list[tuple[str, str, str, int, int]] = [
    ("978-0132350884", "Clean Code", "Robert C. Martin", 3, 3),
    ("978-0201616224", "The Pragmatic Programmer", "Andrew Hunt & David Thomas", 2, 2),
    ("978-0134494166", "Clean Architecture", "Robert C. Martin", 2, 2),
    ("978-0321125217", "Domain-Driven Design", "Eric Evans", 2, 2),
    ("978-0596007126", "Head First Design Patterns", "Eric Freeman & Elisabeth Robson", 3, 3),
    ("978-0134685991", "Effective Java", "Joshua Bloch", 2, 2),
    ("978-1491950357", "Designing Data-Intensive Applications", "Martin Kleppmann", 2, 2),
    ("978-0262033848", "Introduction to Algorithms", "Thomas H. Cormen", 4, 4),
    ("978-0137081073", "The Clean Coder", "Robert C. Martin", 2, 2),
    ("978-0131103627", "The C Programming Language", "Brian W. Kernighan & Dennis M. Ritchie", 3, 3),
]


class SqliteCatalogRepository:
    def __init__(self, db_path: str | Path = "catalog.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @classmethod
    def from_env(cls) -> "SqliteCatalogRepository":
        env_path = os.getenv("CATALOG_DB_PATH", "catalog.db")
        return cls(env_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS books (
                    isbn TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    total_copies INTEGER NOT NULL CHECK (total_copies >= 1),
                    available_copies INTEGER NOT NULL CHECK (
                        available_copies >= 0 AND available_copies <= total_copies
                    )
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    audit_count INTEGER NOT NULL DEFAULT 0 CHECK (audit_count >= 0)
                )
                """
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO audit_state (id, audit_count)
                VALUES (1, 0)
                """
            )

            existing_count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
            if existing_count == 0:
                conn.executemany(
                    """
                    INSERT INTO books (isbn, title, author, total_copies, available_copies)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    DEFAULT_BOOKS,
                )

            conn.commit()

    def list_books(self) -> list[Book]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT isbn, title, author, total_copies, available_copies
                FROM books
                ORDER BY rowid ASC
                """
            ).fetchall()
        return [
            Book(
                isbn=row["isbn"],
                title=row["title"],
                author=row["author"],
                total_copies=row["total_copies"],
                available_copies=row["available_copies"],
            )
            for row in rows
        ]

    def save_book(self, book: Book) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO books (isbn, title, author, total_copies, available_copies)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(isbn) DO UPDATE SET
                    title = excluded.title,
                    author = excluded.author,
                    total_copies = excluded.total_copies,
                    available_copies = excluded.available_copies
                """,
                (
                    book.isbn,
                    book.title,
                    book.author,
                    book.total_copies,
                    book.available_copies,
                ),
            )
            conn.commit()

    def delete_by_isbn(self, isbn: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM books WHERE isbn = ?", (isbn.strip(),))
            conn.commit()

    def get_audit_count(self) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT audit_count FROM audit_state WHERE id = 1"
            ).fetchone()
            return int(row["audit_count"]) if row is not None else 0

    def increment_audit_count(self, step: int = 1) -> int:
        if step < 1:
            return self.get_audit_count()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE audit_state
                SET audit_count = audit_count + ?
                WHERE id = 1
                """,
                (step,),
            )
            conn.commit()
            row = conn.execute(
                "SELECT audit_count FROM audit_state WHERE id = 1"
            ).fetchone()
            return int(row["audit_count"]) if row is not None else 0