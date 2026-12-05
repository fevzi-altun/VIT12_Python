from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


class BookNotFoundError(KeyError):
  """Raised when a requested ISBN does not exist in the catalog."""


class NoCopiesAvailableError(ValueError):
  """Raised when attempting to borrow a book with zero available copies."""


class InvalidCatalogOperationError(ValueError):
  """Raised when input data or a catalog state transition is invalid."""


@dataclass
class Book:
  """Book entity with total and available copy tracking."""

  isbn: str
  title: str
  author: str = "Unknown"
  total_copies: int = 1
  available_copies: int | None = None

  def __post_init__(self) -> None:
    self.isbn = self.isbn.strip()
    self.title = self.title.strip()
    self.author = self.author.strip() or "Unknown"

    if not self.title:
      raise InvalidCatalogOperationError("Book title cannot be empty.")
    if self.total_copies < 1:
      raise InvalidCatalogOperationError("total_copies must be at least 1.")
    if self.available_copies is None:
      self.available_copies = self.total_copies
    if not (0 <= self.available_copies <= self.total_copies):
      raise InvalidCatalogOperationError(
          "available_copies must be between 0 and total_copies."
      )

  @property
  def borrowed_copies(self) -> int:
    return self.total_copies - self.available_copies


class CatalogRepository(ABC):
  """Abstract storage contract for catalog book records."""

  @abstractmethod
  def get(self, isbn: str) -> Book | None:
    raise NotImplementedError

  @abstractmethod
  def upsert(self, isbn: str, book: Book) -> None:
    raise NotImplementedError

  @abstractmethod
  def delete(self, isbn: str) -> Book:
    raise NotImplementedError

  @abstractmethod
  def list_all(self) -> list[Book]:
    raise NotImplementedError

  @abstractmethod
  def count(self) -> int:
    raise NotImplementedError


class InMemoryCatalogRepository(CatalogRepository):
  """Default dictionary-backed in-memory repository."""

  def __init__(self, initial_books: dict[str, Book] | None = None) -> None:
    self._books: dict[str, Book] = (
        dict(initial_books) if initial_books else {}
    )

  def get(self, isbn: str) -> Book | None:
    return self._books.get(isbn)

  def upsert(self, isbn: str, book: Book) -> None:
    self._books[isbn] = book

  def delete(self, isbn: str) -> Book:
    if isbn not in self._books:
      raise BookNotFoundError(
          f"Book with ISBN '{isbn}' does not exist in catalog."
      )
    return self._books.pop(isbn)

  def list_all(self) -> list[Book]:
    return list(self._books.values())

  def count(self) -> int:
    return len(self._books)


class LibraryCatalog:
  """Domain service managing books, borrowing, returns, and audit count."""

  def __init__(self, repository: CatalogRepository | None = None) -> None:
    self._repo: CatalogRepository = repository or InMemoryCatalogRepository()
    self.__audit_count: int = 0

  @property
  def total_books(self) -> int:
    return self._repo.count()

  @property
  def audit_count(self) -> int:
    return self.__audit_count

  @property
  def total_available_copies(self) -> int:
    return sum(book.available_copies for book in self._repo.list_all())

  @property
  def total_borrowed_copies(self) -> int:
    return sum(book.borrowed_copies for book in self._repo.list_all())

  @staticmethod
  def is_valid_isbn(isbn: str) -> bool:
    return len(isbn.strip()) >= 4

  def _get_book_or_raise(self, isbn: str) -> Book:
    book = self._repo.get(isbn)
    if book is None:
      raise BookNotFoundError(
          f"Book with ISBN '{isbn}' does not exist in catalog."
      )
    return book

  def __contains__(self, isbn: object) -> bool:
    return isinstance(isbn, str) and self._repo.get(isbn) is not None

  def __getitem__(self, isbn: str) -> Book:
    return self._get_book_or_raise(isbn)

  def __setitem__(self, isbn: str, book: Book) -> None:
    clean_isbn = isbn.strip()
    if not self.is_valid_isbn(clean_isbn):
      raise InvalidCatalogOperationError(f"Invalid ISBN: '{isbn}'")
    if book.isbn != clean_isbn:
      book.isbn = clean_isbn
    self._repo.upsert(clean_isbn, book)
    self.__audit_count += 1

  def __delitem__(self, isbn: str) -> None:
    self._repo.delete(isbn)
    self.__audit_count += 1

  @classmethod
  def from_title_list(cls, titles: list[str]) -> LibraryCatalog:
    catalog = cls()
    for index, title in enumerate(titles, start=1):
      code = f"AUTO-{index:03d}"
      catalog[code] = Book(isbn=code, title=title)
    return catalog

  def borrow_book(self, isbn: str) -> str:
    book = self._get_book_or_raise(isbn)
    if book.available_copies <= 0:
      raise NoCopiesAvailableError(
          f"Cannot borrow '{book.title}' ({isbn}): 0 available copies left "
          f"(total: {book.total_copies})."
      )
    book.available_copies -= 1
    self.__audit_count += 1
    return (
        f"Borrowed '{book.title}' ({isbn}). "
        f"Remaining copies: {book.available_copies}/{book.total_copies}."
    )

  def return_book(self, isbn: str) -> str:
    book = self._get_book_or_raise(isbn)
    if book.available_copies >= book.total_copies:
      raise InvalidCatalogOperationError(
          f"Cannot return '{book.title}' ({isbn}): all {book.total_copies} "
          "copies are already in the library."
      )
    book.available_copies += 1
    self.__audit_count += 1
    return (
        f"Returned '{book.title}' ({isbn}). "
        f"Available copies: {book.available_copies}/{book.total_copies}."
    )

  def list_books(self) -> list[Book]:
    return self._repo.list_all()
  
  def remove_copy_or_book(self, isbn: str) -> str:
    book = self._get_book_or_raise(isbn)

    if book.borrowed_copies > 0:
        raise ValueError(
            f"Cannot remove copy for '{isbn}': {book.borrowed_copies} copy/copies currently borrowed."
        )

    if book.total_copies > 1:
        book.total_copies -= 1
        book.available_copies -= 1
        if hasattr(self._repo, "save_book"):
            self._repo.save_book(book)
        elif hasattr(self._repo, "save"):
            self._repo.save(book)
        elif hasattr(self._repo, "add"):
            self._repo.add(book)
        return f"Removed 1 copy of '{isbn}'. Remaining copies: {book.total_copies}."

    if hasattr(self._repo, "delete_by_isbn"):
        self._repo.delete_by_isbn(isbn)
    elif hasattr(self._repo, "delete"):
        self._repo.delete(isbn)
    elif hasattr(self._repo, "_books") and isbn in self._repo._books:
        del self._repo._books[isbn]
    return f"Removed last copy and deleted book '{isbn}'."
  @property
  def audit_count(self) -> int:
    repo = getattr(self, "_repo", None)
    if repo is not None and hasattr(repo, "get_audit_count"):
        return repo.get_audit_count()
    return getattr(self, "_audit_count", 0)

  def record_audit(self, step: int = 1) -> int:
    repo = getattr(self, "_repo", None)
    if repo is not None and hasattr(repo, "increment_audit_count"):
        return repo.increment_audit_count(step)
    self._audit_count = getattr(self, "_audit_count", 0) + step
    return self._audit_count