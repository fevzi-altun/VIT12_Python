from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from library import Library
from models.book import Book
from models.user import User

DEFAULT_DATA_FILE = Path("data/library.json")


class JSONStorage:
    def __init__(self, file_path: Path | str = DEFAULT_DATA_FILE) -> None:
        self.file_path = Path(file_path)

    def save(self, library: Library) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        payload: dict[str, Any] = library.to_dict()
        temp_path = self.file_path.with_name(f"{self.file_path.name}.tmp")

        with temp_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())

        os.replace(temp_path, self.file_path)

    def load(self, default_name: str = "City Library") -> Library:
        if not self.file_path.exists():
            return Library(default_name)

        with self.file_path.open("r", encoding="utf-8") as handle:
            raw_data = json.load(handle)

        if not isinstance(raw_data, dict):
            return Library(default_name)

        library = Library.from_dict(raw_data)
        if not library.name:
            library.name = default_name

        self._restore_relationships(library, raw_data)
        return library

    def _restore_relationships(self, library: Library, raw_data: dict[str, Any]) -> None:
        books_by_id: dict[str, Book] = {book.book_id: book for book in library.books}
        users_by_name: dict[str, User] = {user.name: user for user in library.users}

        # Eski JSON'da borrowed_books (başlık listesi) varsa bir defaya mahsus ID'ye çevir
        raw_users = raw_data.get("users", [])
        if isinstance(raw_users, list):
            for raw_user in raw_users:
                if not isinstance(raw_user, dict):
                    continue
                user = users_by_name.get(str(raw_user.get("name", "")).strip())
                if user is None:
                    continue
                if "borrowed_book_ids" not in raw_user and isinstance(raw_user.get("borrowed_books"), list):
                    migrated_ids: list[str] = []
                    for title in raw_user["borrowed_books"]:
                        if not isinstance(title, str):
                            continue
                        match = next(
                            (b for b in library.books if b.title.lower() == title.strip().lower() and not b.is_borrowed),
                            None,
                        )
                        if match is not None and match.book_id not in migrated_ids:
                            migrated_ids.append(match.book_id)
                            match.is_borrowed = True
                            match.borrowed_by = user.name
                    user.borrowed_book_ids = migrated_ids

        # ID tabanlı ilişkileri doğrula ve senkronize et
        valid_user_borrowed_ids: set[str] = set()
        for user in library.users:
            cleaned: list[str] = []
            for book_id in user.borrowed_book_ids:
                book = books_by_id.get(book_id)
                if book is None:
                    continue
                if book_id not in cleaned:
                    cleaned.append(book_id)
                valid_user_borrowed_ids.add(book_id)
                book.is_borrowed = True
                book.borrowed_by = user.name
            user.borrowed_book_ids = cleaned

        for book in library.books:
            if book.book_id in valid_user_borrowed_ids:
                continue
            if book.borrowed_by:
                owner = users_by_name.get(book.borrowed_by)
                if owner is not None and book.book_id not in owner.borrowed_book_ids:
                    owner.borrowed_book_ids.append(book.book_id)
                    book.is_borrowed = True
                    continue
            book.is_borrowed = False
            book.borrowed_by = None