from __future__ import annotations

from dataclasses import dataclass


class NoCopiesAvailableError(ValueError):
  """Raised when attempting to borrow a book with zero available copies."""


@dataclass
class Book:
  """Book entity with total and available copy tracking."""

  isbn: str
  title: str
  author: str = "Unknown"
  total_copies: int = 1
  available_copies: int = 1

  def __post_init__(self) -> None:
    if self.total_copies < 1:
      raise ValueError("total_copies must be at least 1.")
    if not (0 <= self.available_copies <= self.total_copies):
      raise ValueError(
          "available_copies must be between 0 and total_copies."
      )


class LibraryCatalog:
  """Object-oriented catalog managing books, borrowing, and returns."""

  def __init__(self, initial_books: dict[str, Book] | None = None) -> None:
    self._books: dict[str, Book] = (
        dict(initial_books) if initial_books else {}
    )
    self.__audit_count: int = 0

  @property
  def total_books(self) -> int:
    """Return number of distinct book titles in the catalog."""
    return len(self._books)

  @property
  def audit_count(self) -> int:
    """Read-only counter of catalog state changes."""
    return self.__audit_count

  @classmethod
  def from_title_list(cls, titles: list[str]) -> LibraryCatalog:
    """Create a LibraryCatalog instance from a list of book titles."""
    books: dict[str, Book] = {}
    for index, title in enumerate(titles, start=1):
      code = f"AUTO-{index:03d}"
      books[code] = Book(isbn=code, title=title)
    return cls(books)

  @staticmethod
  def is_valid_isbn(isbn: str) -> bool:
    """Check that ISBN is non-empty and at least 4 characters long."""
    return len(isbn.strip()) >= 4

  def __getitem__(self, isbn: str) -> Book:
    """Return book by ISBN or raise KeyError if missing."""
    return self._books[isbn]

  def __setitem__(self, isbn: str, book: Book) -> None:
    """Insert or replace a book entry after validating ISBN."""
    if not self.is_valid_isbn(isbn):
      raise ValueError(f"Invalid ISBN: '{isbn}'")
    self._books[isbn] = book
    self.__audit_count += 1

  def __delitem__(self, isbn: str) -> None:
    """Delete a book by ISBN or raise KeyError if missing."""
    del self._books[isbn]
    self.__audit_count += 1

  def __contains__(self, isbn: object) -> bool:
    """Support 'isbn in catalog' membership checks."""
    return isbn in self._books

  def borrow_book(self, isbn: str) -> str:
    """Borrow one copy; raise KeyError if missing or NoCopiesAvailableError if 0 left."""
    if isbn not in self:
      raise KeyError(f"Book with ISBN '{isbn}' does not exist in catalog.")

    book = self[isbn]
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
    """Return one copy; raise KeyError if missing or ValueError if already full."""
    if isbn not in self:
      raise KeyError(f"Book with ISBN '{isbn}' does not exist in catalog.")

    book = self[isbn]
    if book.available_copies >= book.total_copies:
      raise ValueError(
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
    """Return all books currently registered in the catalog."""
    return list(self._books.values())


# --- Helper Functions ---


def print_catalog_summary(catalog: LibraryCatalog) -> None:
  """Print catalog counts and current book availability."""
  print(
      f"Total titles: {catalog.total_books} | Operations: {catalog.audit_count}"
  )
  for book in catalog.list_books():
    print(
        f"  - {book.isbn}: {book.title} ({book.author}) "
        f"[{book.available_copies}/{book.total_copies} available]"
    )


def run_library_demo() -> None:
  """Demonstrate borrowing, 0-copy error handling, and returning books."""
  catalog = LibraryCatalog()
  catalog["B101"] = Book(
      isbn="B101",
      title="Python Fundamentals",
      total_copies=1,
      available_copies=1,
  )

  # 1. Borrow the only copy -> succeeds (available becomes 0)
  print(catalog.borrow_book("B101"))

  # 2. Try borrowing again when 0 copies remain -> clear NoCopiesAvailableError
  try:
    catalog.borrow_book("B101")
  except NoCopiesAvailableError as exc:
    print("Borrow error:", exc)

  # 3. Return the book -> available becomes 1 again
  print(catalog.return_book("B101"))

  # 4. Try returning when all copies are already back -> clear ValueError
  try:
    catalog.return_book("B101")
  except ValueError as exc:
    print("Return error:", exc)

  print_catalog_summary(catalog)


if __name__ == "__main__":
  run_library_demo()