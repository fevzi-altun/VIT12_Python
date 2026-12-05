from dataclasses import dataclass
import os
from pathlib import Path
import sqlite3

from urllib.parse import unquote, urlparse

from catalog_core import Book


class SqliteCatalogRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @classmethod
    def from_env(cls, env_var: str = "BOOK_CATALOG_DATABASE_URL") -> "SqliteCatalogRepository":
        default_path = Path(__file__).resolve().parent / "catalog.db"
        raw_url = os.getenv(env_var)
        if not raw_url:
            return cls(default_path)

        db_path = cls._parse_sqlite_url(raw_url)
        return cls(db_path)

    @staticmethod
    def _parse_sqlite_url(url: str) -> Path:
        if not url.startswith("sqlite:///"):
            raise ValueError(f"Yalnızca sqlite:/// adresleri destekleniyor, gelen: {url}")

        parsed = urlparse(url)
        # Windows'ta sqlite:///D:/path/to/file.db -> path '/D:/path/to/file.db' olur
        raw_path = unquote(parsed.path)
        if len(raw_path) >= 3 and raw_path[0] == "/" and raw_path[2] == ":":
            raw_path = raw_path[1:]
        return Path(raw_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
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
                    total_copies INTEGER NOT NULL,
                    available_copies INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    audit_count INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO audit_state (id, audit_count)
                VALUES (1, 0)
                """
)
            conn.commit()

    def list_books(self) -> list[Book]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT isbn, title, author, total_copies, available_copies FROM books ORDER BY title"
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

    def get_by_isbn(self, isbn: str) -> Book | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT isbn, title, author, total_copies, available_copies FROM books WHERE isbn = ?",
                (isbn,),
            ).fetchone()
        if row is None:
            return None
        return Book(
            isbn=row["isbn"],
            title=row["title"],
            author=row["author"],
            total_copies=row["total_copies"],
            available_copies=row["available_copies"],
        )

    def save_book(self, book: Book) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO books (isbn, title, author, total_copies, available_copies, borrowed_copies)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(isbn) DO UPDATE SET
                    title = excluded.title,
                    author = excluded.author,
                    total_copies = excluded.total_copies,
                    available_copies = excluded.available_copies,
                    borrowed_copies = excluded.borrowed_copies
                """,
                (
                    book.isbn,
                    book.title,
                    book.author,
                    book.total_copies,
                    book.available_copies,
                    getattr(book, "borrowed_copies", book.total_copies - book.available_copies),
                ),
            )
            conn.commit()
            
    def delete_by_isbn(self, isbn: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM books WHERE isbn = ?", (isbn,))
            conn.commit()
            return cursor.rowcount > 0
    def get_audit_count(self) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT audit_count FROM audit_state WHERE id = 1"
            ).fetchone()
            return int(row[0]) if row is not None else 0

    def increment_audit_count(self, step: int = 1) -> int:
        with self._connect() as conn:
            conn.execute(
                "UPDATE audit_state SET audit_count = audit_count + ? WHERE id = 1",
                (step,),
            )
            conn.commit()
            row = conn.execute(
                "SELECT audit_count FROM audit_state WHERE id = 1"
            ).fetchone()
            return int(row[0]) if row is not None else 0