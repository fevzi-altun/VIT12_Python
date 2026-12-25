from __future__ import annotations

from typing import Any
from uuid import uuid4


def _generate_book_id(prefix: str) -> str:
    clean_prefix = prefix.strip().upper() or "BK"
    return f"{clean_prefix}-{uuid4().hex[:8].upper()}"


class Book:
    id_prefix: str = "BK"

    def __init__(
        self,
        title: str,
        author: str,
        publication_year: int,
        is_borrowed: bool = False,
        borrowed_by: str | None = None,
        book_id: str | None = None,
    ) -> None:
        self.book_id = (
            book_id.strip()
            if isinstance(book_id, str) and book_id.strip()
            else _generate_book_id(self.id_prefix)
        )
        self.title = title.strip()
        self.author = author.strip()
        self.publication_year = int(publication_year)
        self.is_borrowed = bool(is_borrowed)
        self.borrowed_by = (
            borrowed_by.strip()
            if isinstance(borrowed_by, str) and borrowed_by.strip()
            else None
        )

    def show_info(self) -> str:
        status = f"Borrowed by {self.borrowed_by}" if self.is_borrowed else "Available"
        return f"{self.title:<25}{self.author:<25}{self.publication_year:<6}{status:<14}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.__class__.__name__,
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "publication_year": self.publication_year,
            "is_borrowed": self.is_borrowed,
            "borrowed_by": self.borrowed_by,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Book:
        book_type = str(data.get("type", "Book")).strip()
        is_borrowed = data.get("is_borrowed", data.get("isborrowed", False))
        common: dict[str, Any] = {
            "book_id": data.get("book_id"),
            "title": data["title"],
            "author": data["author"],
            "publication_year": data["publication_year"],
            "is_borrowed": bool(is_borrowed),
            "borrowed_by": data.get("borrowed_by"),
        }
        if book_type == "Novel":
            return Novel(genre=data.get("genre"), **common)
        if book_type == "Magazine":
            return Magazine(issue=data.get("issue"), **common)
        return cls(**common)


class Novel(Book):
    id_prefix: str = "NV"

    def __init__(
        self,
        title: str,
        author: str,
        publication_year: int,
        genre: str | None = None,
        is_borrowed: bool = False,
        borrowed_by: str | None = None,
        book_id: str | None = None,
    ) -> None:
        super().__init__(
            title=title,
            author=author,
            publication_year=publication_year,
            is_borrowed=is_borrowed,
            borrowed_by=borrowed_by,
            book_id=book_id,
        )
        self.genre = genre.strip() if isinstance(genre, str) and genre.strip() else None

    def show_info(self) -> str:
        base = super().show_info()
        genre_part = f"Genre: {self.genre}" if self.genre else ""
        return f"{base}{genre_part}"

    def to_dict(self) -> dict[str, Any]:
        payload = super().to_dict()
        payload["genre"] = self.genre
        return payload


class Magazine(Book):
    id_prefix: str = "MG"

    def __init__(
        self,
        title: str,
        author: str,
        publication_year: int,
        issue: str | None = None,
        is_borrowed: bool = False,
        borrowed_by: str | None = None,
        book_id: str | None = None,
    ) -> None:
        super().__init__(
            title=title,
            author=author,
            publication_year=publication_year,
            is_borrowed=is_borrowed,
            borrowed_by=borrowed_by,
            book_id=book_id,
        )
        self.issue = issue.strip() if isinstance(issue, str) and issue.strip() else None

    def show_info(self) -> str:
        base = super().show_info()
        issue_part = f"Issue: {self.issue}" if self.issue else ""
        return f"{base}{issue_part}"

    def to_dict(self) -> dict[str, Any]:
        payload = super().to_dict()
        payload["issue"] = self.issue
        return payload