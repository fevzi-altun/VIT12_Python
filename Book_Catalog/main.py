from __future__ import annotations

from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from catalog_core import (
    Book,
    BookNotFoundError,
    InvalidCatalogOperationError,
    LibraryCatalog,
)
from sqlite_repository import SqliteCatalogRepository

from fastapi import Response

app = FastAPI(title="Book Catalog API", version="1.0.0")


class BookCreateRequest(BaseModel):
    isbn: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    total_copies: int = Field(default=1, ge=1)


class BookResponse(BaseModel):
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int
    borrowed_copies: int


class CatalogSummaryResponse(BaseModel):
    total_books: int
    total_available_copies: int
    total_borrowed_copies: int
    audit_count: int


class ActionMessageResponse(BaseModel):
    message: str
    audit_count: int


def _to_book_response(book: Book) -> BookResponse:
    return BookResponse(
        isbn=book.isbn,
        title=book.title,
        author=book.author,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
        borrowed_copies=book.borrowed_copies,
    )


def get_repository() -> SqliteCatalogRepository:
    return SqliteCatalogRepository.from_env()


def get_catalog(
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> LibraryCatalog:
    return LibraryCatalog(books=repo.list_books(), repo=repo)


BASE_DIR = Path(__file__).resolve().parent

@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html_path = BASE_DIR / "static" / "index.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Book Catalog API çalışıyor</h1>")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/books", response_model=list[BookResponse])
def list_books(
    catalog: LibraryCatalog = Depends(get_catalog),
) -> list[BookResponse]:
    return [_to_book_response(book) for book in catalog.list_books()]


@app.post(
    "/books",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
)
def upsert_book(
    payload: BookCreateRequest,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> BookResponse:
    try:
        book, _ = catalog.upsert_book(
            isbn=payload.isbn,
            title=payload.title,
            author=payload.author,
            copies=payload.total_copies,
        )
        repo.save_book(book)
        repo.increment_audit_count()
        return _to_book_response(book)
    except InvalidCatalogOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc


@app.post("/books/{isbn}/borrow", response_model=BookResponse)
def borrow_book(
    isbn: str,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> BookResponse:
    try:
        book = catalog.borrow_book(isbn)
        repo.save_book(book)
        repo.increment_audit_count()
        return _to_book_response(book)
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except InvalidCatalogOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@app.post("/books/{isbn}/return", response_model=BookResponse)
def return_book(
    isbn: str,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> BookResponse:
    try:
        book = catalog.return_book(isbn)
        repo.save_book(book)
        repo.increment_audit_count()
        return _to_book_response(book)
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except InvalidCatalogOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@app.delete("/books/{isbn}", response_model=ActionMessageResponse)
def delete_book(
    isbn: str,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> ActionMessageResponse:
    try:
        message, deleted = catalog.remove_copy_or_book(isbn)
        if deleted:
            repo.delete_by_isbn(isbn)
        else:
            repo.save_book(catalog[isbn])
        new_audit_count = repo.increment_audit_count()
        return ActionMessageResponse(message=message, audit_count=new_audit_count)
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except InvalidCatalogOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@app.get("/summary", response_model=CatalogSummaryResponse)
def get_summary(
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> CatalogSummaryResponse:
    return CatalogSummaryResponse(
        total_books=catalog.total_books,
        total_available_copies=catalog.total_available_copies,
        total_borrowed_copies=catalog.total_borrowed_copies,
        audit_count=repo.get_audit_count(),
    )


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)