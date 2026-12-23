from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from library import Library, LibraryStorageError
from models.book import Book
from models.user import User

logger = logging.getLogger(__name__)

DEFAULT_DATA_FILE = Path("data/library.json")


class JSONStorage:
    """Handles JSON persistence for Library instances."""

    def __init__(self, file_path: str | Path = DEFAULT_DATA_FILE) -> None:
        self.file_path = Path(file_path)

    def save(self, library: Library) -> None:
        """Persist library state atomically to JSON."""
        tmp_path = self.file_path.with_suffix(f"{self.file_path.suffix}.tmp")
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            payload: dict[str, Any] = library.to_dict()
            with tmp_path.open("w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            tmp_path.replace(self.file_path)
        except (OSError, TypeError, ValueError) as exc:
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass
            raise LibraryStorageError(
                f"Failed to save library data to '{self.file_path}': {exc}"
            ) from exc

    def load(self, default_name: str = "City Library") -> Library:
        """Load library state from JSON and restore book-user relationships."""
        if not self.file_path.exists():
            return Library(name=default_name)

        try:
            raw = self.file_path.read_text(encoding="utf-8").strip()
            if not raw:
                return Library(name=default_name)
            data = json.loads(raw)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LibraryStorageError(
                f"Failed to load library data from '{self.file_path}': {exc}"
            ) from exc

        if not isinstance(data, dict):
            raise LibraryStorageError("Invalid JSON root: expected an object.")

        books: list[Book] = []
        for item in data.get("books", []):
            if isinstance(item, dict):
                try:
                    books.append(Book.from_dict(item))
                except (KeyError, TypeError, ValueError) as exc:
                    logger.warning("Skipping corrupt book record: %s", exc)

        users: list[User] = []
        for item in data.get("users", []):
            if isinstance(item, dict):
                try:
                    users.append(User.from_dict(item))
                except (KeyError, TypeError, ValueError) as exc:
                    logger.warning("Skipping corrupt user record: %s", exc)

        library = Library(
            name=data.get("name", default_name),
            books=books,
            users=users,
        )
        library._restore_relationships()
        return library
