class Library:

  def __init__(self, initial_books: dict[str, str] | None = None) -> None:
    self.catalog: dict[str, str] = {}
    self._lower_map: dict[str, str] = {}

    if initial_books:
      for title, status in initial_books.items():
        self._store_book(title, status)

  def _find_original_key(self, title: str) -> str | None:
    return self._lower_map.get(title.strip().lower())

  def _store_book(self, title: str, status: str) -> str | None:
    clean_title = title.strip()
    key_lower = clean_title.lower()

    if not clean_title or key_lower in self._lower_map:
      return None

    self.catalog[clean_title] = status
    self._lower_map[key_lower] = clean_title
    return clean_title

  def get_books(self) -> dict[str, str]:
    return dict(self.catalog)

  def get_status(self, title: str) -> str | None:
    orig_key = self._find_original_key(title)
    return self.catalog.get(orig_key) if orig_key is not None else None

  def add_book(self, title: str, status: str = "Available") -> bool:
    return self._store_book(title, status) is not None

  def remove_book(self, title: str) -> str | None:
    orig_key = self._find_original_key(title)
    if orig_key is None:
      return None

    del self.catalog[orig_key]
    del self._lower_map[orig_key.lower()]
    return orig_key

  def borrow_book(self, title: str) -> tuple[bool, str | None]:
    orig_key = self._find_original_key(title)
    if orig_key is None:
      return False, None

    if self.catalog[orig_key] == "Available":
      self.catalog[orig_key] = "Checked Out"
      return True, orig_key

    return False, orig_key

  def return_book(self, title: str) -> tuple[bool, str | None]:
    orig_key = self._find_original_key(title)
    if orig_key is None:
      return False, None

    if self.catalog[orig_key] == "Available":
      return False, orig_key

    self.catalog[orig_key] = "Available"
    return True, orig_key


def run_add(lib: Library, title: str, status: str = "Available") -> None:
  if lib.add_book(title, status):
    print(f"Added '{title.strip()}' ({status}).")
  else:
    print(f"Could not add '{title}' (already exists or invalid).")


def run_remove(lib: Library, title: str) -> None:
  removed = lib.remove_book(title)
  if removed:
    print(f"Removed '{removed}' from the library.")
  else:
    print(f"'{title}' does not exist in the library.")


def run_borrow(lib: Library, title: str) -> None:
  ok, book = lib.borrow_book(title)
  if ok:
    print(f"You borrowed '{book}'.")
  elif book:
    print(f"'{book}' is currently {lib.get_status(book)}.")
  else:
    print(f"'{title}' does not exist in the library.")


def run_return(lib: Library, title: str) -> None:
  ok, book = lib.return_book(title)
  if ok:
    print(f"You returned '{book}'.")
  elif book:
    print(f"'{book}' is already Available.")
  else:
    print(f"'{title}' does not belong to this library.")


def print_catalog(lib: Library) -> None:
  print("\n--- Library Catalog ---")
  books = lib.get_books()
  if not books:
    print("(Catalog is empty)")
    return
  for title, status in books.items():
    print(f"- {title}: {status}")


if __name__ == "__main__":
  initial_library = {
      "Python101": "Available",
      "DataScience": "Available",
      "Algorithms": "Available",
  }

  lib = Library(initial_library)
  print_catalog(lib)

  run_borrow(lib, "  python101 ")
  run_borrow(lib, "PYTHON101")
  run_return(lib, "python101")
  run_add(lib, "LinearAlgebra")
  run_add(lib, "linearalgebra")
  run_remove(lib, "DataScience")

  print_catalog(lib)