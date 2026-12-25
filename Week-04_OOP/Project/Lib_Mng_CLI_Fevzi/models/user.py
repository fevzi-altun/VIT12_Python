from __future__ import annotations

import hashlib
import hmac
import os
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from models.book import Book


def _hash_password(password: str, salt_hex: str | None = None) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}${digest.hex()}"


class User:
    def __init__(
        self,
        name: str,
        password: str | None = None,
        password_hash: str | None = None,
        borrowed_book_ids: list[str] | None = None,
    ) -> None:
        self.name = name.strip()
        if password_hash:
            self.password_hash = password_hash
        elif password is not None:
            self.password_hash = _hash_password(password)
        else:
            raise ValueError("Either password or password_hash must be provided.")

        cleaned_ids: list[str] = []
        for book_id in borrowed_book_ids or []:
            if isinstance(book_id, str):
                trimmed = book_id.strip()
                if trimmed and trimmed not in cleaned_ids:
                    cleaned_ids.append(trimmed)
        self.borrowed_book_ids: list[str] = cleaned_ids

    def check_password(self, password: str) -> bool:
        if "$" not in self.password_hash:
            return False
        salt_hex, expected_hex = self.password_hash.split("$", 1)
        computed = _hash_password(password, salt_hex=salt_hex)
        _, computed_hex = computed.split("$", 1)
        return hmac.compare_digest(computed_hex, expected_hex)

    def borrow_book(self, book: Book) -> bool:
        if book.is_borrowed:
            return False
        if book.book_id in self.borrowed_book_ids:
            return False
        book.is_borrowed = True
        book.borrowed_by = self.name
        self.borrowed_book_ids.append(book.book_id)
        return True

    def return_book(self, book: Book) -> bool:
        if book.book_id not in self.borrowed_book_ids:
            return False
        self.borrowed_book_ids.remove(book.book_id)
        if book.borrowed_by == self.name:
            book.is_borrowed = False
            book.borrowed_by = None
        return True

    def show_borrowed_book_ids(self) -> list[str]:
        return list(self.borrowed_book_ids)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "password_hash": self.password_hash,
            "borrowed_book_ids": list(self.borrowed_book_ids),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> User:
        raw_ids = data.get("borrowed_book_ids")
        if not isinstance(raw_ids, list):
            raw_ids = []
        return cls(
            name=data["name"],
            password_hash=data.get("password_hash"),
            borrowed_book_ids=[x for x in raw_ids if isinstance(x, str)],
        )