from pathlib import Path
import json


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


def load_library_from_json(file_path: str | Path) -> dict[str, str]:
  path = Path(file_path)
  if not path.exists():
    raise FileNotFoundError(f"Katalog dosyası bulunamadı: {path}")

  with path.open("r", encoding="utf-8") as f:
    data = json.load(f)

  if not isinstance(data, dict):
    raise ValueError("JSON kök yapısı bir sözlük (dict) olmalıdır.")

  return {str(k): str(v) for k, v in data.items()}


def generate_sample_json(file_path: str | Path) -> dict[str, str]:
  sample: dict[str, str] = {f"Book{i:03d}": "Available" for i in range(1, 8)}
  for title in ("Python101", "DataScience", "Algorithms"):
    sample[title] = "Available"

  Path(file_path).write_text(
      json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8"
  )
  return sample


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
  print(f"Total books: {len(books)}")
  for title, status in books.items():
    print(f"- {title}: {status}")


if __name__ == "__main__":
  json_file = Path("initial_library.json")

  # Dosya yoksa 10 kitaplık örnek bir JSON dosyası üretir
  if not json_file.exists():
    generate_sample_json(json_file)

  initial_library = load_library_from_json(json_file)
  lib = Library(initial_library)
  print_catalog(lib)

  print("\nBorrow the book 'python101'")
  run_borrow(lib, "  python101 ")

  print("\nBorrow the book 'PYTHON101'")
  run_borrow(lib, "PYTHON101")

  print("\nReturn the book 'PYTHON101'")
  run_return(lib, "python101")

  print("\nAdd the book 'Linear Algebra'")
  run_add(lib, "Linear Algebra")

  print("\nRmove the book 'Book002'")
  run_remove(lib, "Book002")
  print_catalog(lib)