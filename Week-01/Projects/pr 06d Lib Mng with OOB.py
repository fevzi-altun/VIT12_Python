from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Book:
  """Veri odaklı kitap modeli (__init__ ve __repr__ otomatik üretilir)."""

  isbn: str
  title: str
  author: str = "Unknown"
  available_copies: int = 1


class LibraryCatalog:
  """Kitap koleksiyonunu yöneten nesne yönelimli katalog sınıfı."""

  def __init__(self, initial_books: dict[str, Book] | None = None) -> None:
    # İç katalog verisi: doğrudan dışarıdan kurcalanmasın diye _books ile başlıyoruz
    self._books: dict[str, Book] = (
        dict(initial_books) if initial_books else {}
    )
    # Name mangling örneği: alt sınıflarla isim çakışmasını azaltmak için __
    self.__audit_count: int = 0

  # --- @property: Metodu özellik gibi okuma ---
  @property
  def total_books(self) -> int:
    """Katalogdaki farklı kitap sayısını parantezsiz okunur şekilde döndürür."""
    return len(self._books)

  @property
  def audit_count(self) -> int:
    """Dışarıya salt-okunur (read-only) erişim sağlar."""
    return self.__audit_count

  # --- @classmethod: Alternatif kurucu / farklı kaynaktan nesne üretme ---
  @classmethod
  def from_title_list(cls, titles: list[str]) -> LibraryCatalog:
    """Yalnızca kitap adlarından oluşan listeden hızlıca katalog üretir."""
    books: dict[str, Book] = {}
    for index, title in enumerate(titles, start=1):
      code = f"AUTO-{index:03d}"
      books[code] = Book(isbn=code, title=title)
    return cls(books)

  # --- @staticmethod: Sınıf veya nesne durumuna bağlı olmayan yardımcı kontrol ---
  @staticmethod
  def is_valid_isbn(isbn: str) -> bool:
    """ISBN'in boş olmadığını ve en az 4 karakter içerdiğini kontrol eder."""
    cleaned = isbn.strip()
    return len(cleaned) >= 4

  # --- Dunder Metotlar: [], in, del davranışları ---
  def __getitem__(self, isbn: str) -> Book:
    """catalog[isbn] -> Kitabı döndürür; yoksa KeyError fırlatır."""
    return self._books[isbn]

  def __setitem__(self, isbn: str, book: Book) -> None:
    """catalog[isbn] = book -> Yeni kitap ekler veya günceller."""
    if not self.is_valid_isbn(isbn):
      raise ValueError(f"Invalid ISBN: '{isbn}'")
    self._books[isbn] = book
    self.__audit_count += 1

  def __delitem__(self, isbn: str) -> None:
    """del catalog[isbn] -> Kitabı siler; yoksa KeyError fırlatır."""
    del self._books[isbn]
    self.__audit_count += 1

  def __contains__(self, isbn: object) -> bool:
    """isbn in catalog -> Kitap katalogda var mı kontrol eder."""
    return isbn in self._books

  # --- Normal Örnek Metotları (self) ---
  def borrow_book(self, isbn: str) -> bool:
    """Kitap varsa ve kopya sayısı 0'dan büyükse 1 adet ödünç verir."""
    if isbn not in self:
      return False
    book = self[isbn]
    if book.available_copies <= 0:
      return False
    book.available_copies -= 1
    self.__audit_count += 1
    return True

  def list_books(self) -> list[Book]:
    """Katalogdaki tüm Book nesnelerini liste olarak döndürür."""
    return list(self._books.values())


# --- Bağımsız Yardımcı Fonksiyon ---


def print_catalog_summary(catalog: LibraryCatalog) -> None:
  """Katalog özetini ve kitapları ekrana yazdırır."""
  print(
      f"Total titles: {catalog.total_books} | Operations: {catalog.audit_count}"
  )
  for book in catalog.list_books():
    print(f"  - {book.isbn}: {book.title} ({book.author}) [{book.available_copies} left]")


def run_library_demo() -> None:
  """Kütüphane sınıfını adım adım çalıştırır."""
  catalog = LibraryCatalog()

  # [] ataması (__setitem__) ve varsayılan parametreli Book nesnesi
  catalog["B101"] = Book(isbn="B101", title="Python Fundamentals", available_copies=2)
  catalog["B102"] = Book(isbn="B102", title="Data Structures")  # author & copies varsayılan

  # 'in' (__contains__) ve '[]' okuma (__getitem__)
  if "B101" in catalog:
    print("Found:", catalog["B101"].title)

  # Ödünç alma ve @property okuma
  catalog.borrow_book("B101")
  print_catalog_summary(catalog)

  # Silme (__delitem__)
  del catalog["B102"]
  print_catalog_summary(catalog)

  # @classmethod ile alternatif üretim
  quick_catalog = LibraryCatalog.from_title_list(["Clean Code", "Refactoring"])
  print_catalog_summary(quick_catalog)

myBook = Book("12345678", "Mutlulugun zaferi")

run_library_demo()