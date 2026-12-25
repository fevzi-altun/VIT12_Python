from __future__ import annotations

from typing import Any

from models.book import Book, Magazine, Novel
from models.user import User

class Library:
    def __init__(self, name: str) -> None:
        self.name = name.strip()
        self.books: list[Book] = []
        self.users: list[User] = []

    def add_book(self, book: Book) -> tuple[bool, str]:
        if any(existing.book_id == book.book_id for existing in self.books):
            return False, f"Book ID already exists: {book.book_id}"
        self.books.append(book)
        return True, f"Added '{book.title}'."

    def add_user(self, user: User) -> tuple[bool, str]:
        if self.search_user(user.name) is not None:
            return False, f"User '{user.name}' already exists."
        self.users.append(user)
        return True, f"Registered '{user.name}'."

    def search_user(self, name: str) -> User | None:
        if not isinstance(name, str):
            return None
        target = name.strip().lower()
        return next(
            (u for u in self.users if u.name.strip().lower() == target),
            None,
        )

    def search_book_by_id(self, book_id: str) -> Book | None:
        if not isinstance(book_id, str):
            return None
        target = book_id.strip().lower()
        return next(
            (b for b in self.books if b.book_id.lower() == target),
            None,
        )

    def search_books_by_title(self, title: str) -> list[Book]:
        if not isinstance(title, str):
            return []
        target = title.strip().lower()
        if not target:
            return []
        return [
            b for b in self.books
            if isinstance(b.title, str) and b.title.strip().lower() == target
        ]

    def borrow_book_by_id(self, user: User, book_id: str) -> tuple[bool, str]:
        book = self.search_book_by_id(book_id)
        if book is None:
            return False, "Book not found."
        if book.is_borrowed:
            owner = book.borrowed_by or "another user"
            return False, f"'{book.title}' is already borrowed by {owner}."
        if not user.borrow_book(book):
            return False, f"Could not borrow '{book.title}'."
        return True, f"Borrowed '{book.title}'."

    def return_book_by_id(self, user: User, book_id: str) -> tuple[bool, str]:
        book = self.search_book_by_id(book_id)
        if book is None:
            return False, "Book not found."
        if book_id not in user.borrowed_book_ids:
            return False, f"You did not borrow '{book.title}'."
        if not user.return_book(book):
            return False, f"Could not return '{book.title}'."
        return True, f"Returned '{book.title}'."

    def get_borrowed_books_for_user(self, user: User) -> list[Book]:
        books: list[Book] = []
        for book_id in user.show_borrowed_book_ids():
            book = self.search_book_by_id(book_id)
            if book is not None:
                books.append(book)
        return books

    def show_books_grouped(self) -> dict[str, list[str]]:
        groups: dict[str, list[str]] = {
            "Novels": [],
            "Magazines": [],
            "Books": [],
        }
        for book in self.books:
            if isinstance(book, Novel):
                groups["Novels"].append(book.show_info())
            elif isinstance(book, Magazine):
                groups["Magazines"].append(book.show_info())
            else:
                groups["Books"].append(book.show_info())
        return groups

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "books": [book.to_dict() for book in self.books],
            "users": [user.to_dict() for user in self.users],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Library:
        library = cls(name=str(data.get("name", "Library")))

        raw_books = data.get("books", [])
        if isinstance(raw_books, list):
            for raw_book in raw_books:
                if isinstance(raw_book, dict):
                    library.books.append(Book.from_dict(raw_book))

        raw_users = data.get("users", [])
        if isinstance(raw_users, list):
            for raw_user in raw_users:
                if isinstance(raw_user, dict):
                    library.users.append(User.from_dict(raw_user))

        return library