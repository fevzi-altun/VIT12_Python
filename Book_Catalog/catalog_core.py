from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator


class CatalogError(Exception):
    """Base error for catalog domain operations."""


class BookNotFoundError(CatalogError):
    """Raised when a requested ISBN does not exist in the catalog."""


class InvalidCatalogOperationError(CatalogError):
    """Raised when a catalog state transition violates domain invariants."""


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        self.isbn = self.isbn.strip()
        self.title = self.title.strip()
        self.author = self.author.strip()

        if not self.isbn:
            raise InvalidCatalogOperationError("ISBN boş olamaz.")
        if not self.title:
            raise InvalidCatalogOperationError("Kitap adı boş olamaz.")
        if not self.author:
            raise InvalidCatalogOperationError("Yazar adı boş olamaz.")
        if self.total_copies < 1:
            raise InvalidCatalogOperationError("Toplam kopya sayısı en az 1 olmalıdır.")

        if self.available_copies is None:
            self.available_copies = self.total_copies

        if self.available_copies < 0 or self.available_copies > self.total_copies:
            raise InvalidCatalogOperationError(
                "Mevcut kopya sayısı 0 ile toplam kopya sayısı arasında olmalıdır."
            )

    @property
    def borrowed_copies(self) -> int:
        return self.total_copies - self.available_copies

    def add_copies(self, count: int, title: str | None = None, author: str | None = None) -> None:
        if count < 1:
            raise InvalidCatalogOperationError("Eklenecek kopya sayısı en az 1 olmalıdır.")
        self.total_copies += count
        self.available_copies += count
        if title and title.strip():
            self.title = title.strip()
        if author and author.strip():
            self.author = author.strip()

    def borrow(self) -> None:
        if self.available_copies <= 0:
            raise InvalidCatalogOperationError("Ödünç verilebilecek müsait kopya yok.")
        self.available_copies -= 1

    def return_copy(self) -> None:
        if self.borrowed_copies <= 0:
            raise InvalidCatalogOperationError("İade edilecek ödünç kopya yok.")
        self.available_copies += 1

    def remove_copy_or_book(self) -> tuple[str, bool]:
        """
        Returns (message, deleted_completely).
        Blocks deletion if any copy is currently borrowed.
        """
        if self.borrowed_copies > 0:
            raise InvalidCatalogOperationError(
                "Ödünçte kopyası bulunan kitap silinemez veya azaltılamaz."
            )
        if self.total_copies > 1:
            self.total_copies -= 1
            self.available_copies -= 1
            return (
                f"'{self.title}' için 1 kopya azaltıldı (kalan: {self.total_copies}).",
                False,
            )
        return (f"'{self.title}' katalogdan tamamen silindi.", True)


class LibraryCatalog:
    def __init__(self, books: list[Book] | None = None, repo: object | None = None) -> None:
        self._books: dict[str, Book] = {}
        self._repo = repo
        self._memory_audit_count: int = 0
        for book in books or []:
            self._books[book.isbn] = book

    def __contains__(self, isbn: object) -> bool:
        if not isinstance(isbn, str):
            return False
        return isbn.strip() in self._books

    def __getitem__(self, isbn: str) -> Book:
        key = isbn.strip()
        if key not in self._books:
            raise BookNotFoundError(f"ISBN '{key}' bulunamadı.")
        return self._books[key]

    def __setitem__(self, isbn: str, book: Book) -> None:
        self._books[isbn.strip()] = book

    def __iter__(self) -> Iterator[Book]:
        return iter(self._books.values())

    @property
    def audit_count(self) -> int:
        if self._repo is not None and hasattr(self._repo, "get_audit_count"):
            return int(self._repo.get_audit_count())
        return self._memory_audit_count

    @property
    def total_books(self) -> int:
        return len(self._books)

    @property
    def total_available_copies(self) -> int:
        return sum(book.available_copies for book in self._books.values())

    @property
    def total_borrowed_copies(self) -> int:
        return sum(book.borrowed_copies for book in self._books.values())

    def list_books(self) -> list[Book]:
        return list(self._books.values())

    def upsert_book(self, isbn: str, title: str, author: str, copies: int) -> tuple[Book, bool]:
        """Returns (book, created_new)."""
        key = isbn.strip()
        if key in self._books:
            existing = self._books[key]
            existing.add_copies(copies, title=title, author=author)
            return existing, False

        created = Book(
            isbn=key,
            title=title,
            author=author,
            total_copies=copies,
            available_copies=copies,
        )
        self._books[key] = created
        return created, True

    def borrow_book(self, isbn: str) -> Book:
        book = self[isbn]
        book.borrow()
        return book

    def return_book(self, isbn: str) -> Book:
        book = self[isbn]
        book.return_copy()
        return book

    def remove_copy_or_book(self, isbn: str) -> tuple[str, bool]:
        key = isbn.strip()
        book = self[key]
        message, deleted = book.remove_copy_or_book()
        if deleted:
            del self._books[key]
        return message, deleted