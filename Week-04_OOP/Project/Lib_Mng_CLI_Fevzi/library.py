from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any
from models.book import Book
from models.user import User

logger = logging.getLogger(__name__)


class LibraryStorageError(Exception):
    """Raised when saving or loading library data fails."""


class Library:
    """Coordinates books, users, authentication, and JSON persistence."""

    def __init__(
        self,
        name: str = "City Library",
        books: list[Book] | None = None,
        users: list[User] | None = None,
    ) -> None:
        cleaned_name = name.strip() if isinstance(name, str) else ""
        self.name = cleaned_name or "City Library"
        self.books: list[Book] = [b for b in (books or []) if isinstance(b, Book)]
        self.users: list[User] = [u for u in (users or []) if isinstance(u, User)]

    def add_book(self, book: Book) -> tuple[bool, str]:
        if not isinstance(book, Book) or not book.title.strip():
            return False, "Invalid book."
        if self.search_book(book.title) is not None:
            return False, "Book already exists."
        book.title = book.title.strip()
        self.books.append(book)
        return True, "Book added."

    def add_user(self, user: User) -> tuple[bool, str]:
        if not isinstance(user, User) or not user.name.strip():
            return False, "Invalid user."
        normalized_name = user.name.strip()
        if self.search_user(normalized_name) is not None:
            return False, "User already exists."
        user.name = normalized_name
        self.users.append(user)
        return True, "User added."

    def search_book(self, title: str) -> Book | None:
        if not isinstance(title, str):
            return None
        target = title.strip().lower()
        return next(
            (b for b in self.books if b.title.strip().lower() == target),
            None,
        )

    def search_user(self, name: str) -> User | None:
        if not isinstance(name, str):
            return None
        target = name.strip().lower()
        return next(
            (u for u in self.users if u.name.strip().lower() == target),
            None,
        )

    def login(self, name: str, password: str) -> User | None:
        user = self.search_user(name)
        if user is None:
            return None
        if hasattr(user, "check_password"):
            return user if user.check_password(password) else None
        return user if user.password == password else None

    def show_all_books(self) -> list[str]:
        return [book.show_info() for book in self.books]

    def borrow_book(self, user: User, title: str) -> tuple[bool, str]:
        if not isinstance(user, User):
            return False, "Invalid user."
        book = self.search_book(title)
        if book is None:
            return False, "Book not found."
        if not user.borrow_book(book):
            return False, "Book is not available or already borrowed."
        return True, f"Borrowed '{book.title}'."

    def return_book(self, user: User, title: str) -> tuple[bool, str]:
        if not isinstance(user, User):
            return False, "Invalid user."
        book = self.search_book(title)
        if book is None:
            return False, "Book not found."
        if not user.return_book(book):
            return False, "You have not borrowed this book."
        return True, f"Returned '{book.title}'."

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "books": [book.to_dict() for book in self.books],
            "users": [user.to_dict() for user in self.users],
        }

    def save(self, file_path: str | Path) -> None:
        path = Path(file_path)
        tmp_path = path.with_suffix(f"{path.suffix}.tmp")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tmp_path.open("w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
            tmp_path.replace(path)
        except (OSError, TypeError, ValueError) as exc:
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass
            raise LibraryStorageError(f"Failed to save '{path}': {exc}") from exc

    @classmethod
    def load(cls, file_path: str | Path, default_name: str = "City Library") -> Library:
        path = Path(file_path)
        if not path.exists():
            return cls(name=default_name)

        try:
            raw = path.read_text(encoding="utf-8").strip()
            if not raw:
                return cls(name=default_name)
            data = json.loads(raw)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LibraryStorageError(f"Failed to load '{path}': {exc}") from exc

        if not isinstance(data, dict):
            raise LibraryStorageError("Invalid JSON root: expected object.")

        books: list[Book] = []
        for item in data.get("books", []):
            if isinstance(item, dict):
                try:
                    books.append(Book.from_dict(item))
                except (KeyError, TypeError, ValueError) as exc:
                    logger.warning("Skipping corrupt book entry: %s", exc)

        users: list[User] = []
        for item in data.get("users", []):
            if isinstance(item, dict):
                try:
                    users.append(User.from_dict(item))
                except (KeyError, TypeError, ValueError) as exc:
                    logger.warning("Skipping corrupt user entry: %s", exc)

        library = cls(
            name=data.get("name", default_name),
            books=books,
            users=users,
        )
        library._restore_relationships()
        return library

    def _restore_relationships(self) -> None:
        books_by_title = {b.title.strip().lower(): b for b in self.books}
        users_by_name = {u.name.strip().lower(): u for u in self.users}

        for book in self.books:
            book.is_borrowed = False
            book.borrowed_by = None

        for user in self.users:
            valid_titles: list[str] = []
            for title in user.borrowed_books:
                book = books_by_title.get(title.strip().lower())
                if book is None or book.is_borrowed:
                    continue
                book.is_borrowed = True
                book.borrowed_by = user.name
                valid_titles.append(book.title)
            user.borrowed_books = valid_titles

        for book in self.books:
            if book.borrowed_by:
                owner = users_by_name.get(book.borrowed_by.strip().lower())
                if owner is not None and book.title not in owner.borrowed_books:
                    owner.borrowed_books.append(book.title)