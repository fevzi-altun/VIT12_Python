from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from pathlib import Path
from fastapi.responses import FileResponse
from catalog_core import (
    Book,
    BookNotFoundError,
    InvalidCatalogOperationError,
    LibraryCatalog,
    NoCopiesAvailableError,
)
from sqlite_repository import SqliteCatalogRepository



app = FastAPI(
    title="LibraryCatalog API",
    description="Object-oriented book catalog service built with FastAPI.",
    version="0.1.0",
)


# --- Pydantic Schemas ---


class BookCreateRequest(BaseModel):
    isbn: str = Field(..., min_length=4, description="Unique ISBN (min 4 chars)")
    title: str = Field(..., min_length=1, description="Book title")
    author: str = Field(default="Unknown", description="Book author")
    total_copies: int = Field(default=1, ge=1, description="Total number of copies")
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


class ActionResponse(BaseModel):
    message: str
    book: BookResponse


# --- Repository & Catalog Helpers ---


def get_repository() -> SqliteCatalogRepository:
    return SqliteCatalogRepository.from_env()


def _seed_initial_books(catalog: LibraryCatalog, repo: SqliteCatalogRepository) -> None:
    initial_books = [
        Book(
            isbn="B101",
            title="Python Fundamentals",
            author="Guido van Rossum",
            total_copies=2,
        ),
        Book(
            isbn="B102",
            title="Clean Code",
            author="Robert C. Martin",
            total_copies=1,
        ),
    ]
    for book in initial_books:
        catalog[book.isbn] = book
        repo.save_book(book)


def _sync_catalog_to_db(catalog: LibraryCatalog, repo: SqliteCatalogRepository) -> None:
    for book in catalog.list_books():
        repo.save_book(book)


def _load_catalog(repo: SqliteCatalogRepository) -> LibraryCatalog:
    catalog = LibraryCatalog()
    saved_books = repo.list_books()
    if not saved_books:
        _seed_initial_books(catalog, repo)
        return catalog

    for book in saved_books:
        catalog[book.isbn] = book
    return catalog


def get_catalog(
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> LibraryCatalog:
    return _load_catalog(repo)


def _to_book_response(book: Book) -> BookResponse:
    return BookResponse(
        isbn=book.isbn,
        title=book.title,
        author=book.author,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
        borrowed_copies=book.borrowed_copies,
    )


# --- Endpoints ---
BASE_DIR = Path(__file__).resolve().parent


@app.get("/", include_in_schema=False)
def read_index() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/summary", response_model=CatalogSummaryResponse)
def get_summary(
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> CatalogSummaryResponse:
    audit_count = (
        repo.get_audit_count()
        if hasattr(repo, "get_audit_count")
        else getattr(catalog, "audit_count", 0)
    )
    return CatalogSummaryResponse(
        total_books=catalog.total_books,
        total_available_copies=catalog.total_available_copies,
        total_borrowed_copies=catalog.total_borrowed_copies,
        audit_count=audit_count,
    )


@app.get("/books", response_model=list[BookResponse])
def list_books(
    catalog: LibraryCatalog = Depends(get_catalog),
) -> list[BookResponse]:
    return [_to_book_response(book) for book in catalog.list_books()]


@app.get("/books/{isbn}", response_model=BookResponse)
def get_book(
    isbn: str, catalog: LibraryCatalog = Depends(get_catalog)
) -> BookResponse:
    try:
        return _to_book_response(catalog[isbn])
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@app.post(
    "/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED
)
def upsert_book(
    payload: BookCreateRequest,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> BookResponse:
    try:
        book = Book(
            isbn=payload.isbn,
            title=payload.title,
            author=payload.author,
            total_copies=payload.total_copies,
        )
        catalog[payload.isbn] = book
        repo.save_book(book)
        if hasattr(repo, "increment_audit_count"):
            repo.increment_audit_count()
        return _to_book_response(book)
    except InvalidCatalogOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc

@app.post("/books", status_code=status.HTTP_201_CREATED)
def add_book(
    payload: BookCreateRequest,  # sendeki istek modeli adı
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
):
    try:
        book = catalog.add_book(...)  # sendeki metod ve parametreler
        if hasattr(repo, "save_book"):
            repo.save_book(book)
        if hasattr(repo, "increment_audit_count"):
            repo.increment_audit_count()
        return book
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    
@app.post("/books/{isbn}/borrow", status_code=status.HTTP_200_OK)
def borrow_book(
    isbn: str,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
):
    try:
        book = catalog.borrow_book(isbn)
        if hasattr(repo, "save_book"):
            repo.save_book(book)
        if hasattr(repo, "increment_audit_count"):
            repo.increment_audit_count()
        return _to_book_response(book)  # veya sendeki dönüş ifadesi
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except (InvalidCatalogOperationError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc

@app.post("/books/{isbn}/return", response_model=ActionResponse)
def return_book(
    isbn: str,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> ActionResponse:
    try:
        message = catalog.return_book(isbn)
        book = catalog[isbn]
        repo.save_book(book)
        return ActionResponse(message=message, book=_to_book_response(book))
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except InvalidCatalogOperationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc


@app.delete("/books/{isbn}", status_code=status.HTTP_200_OK)
def delete_book(
    isbn: str,
    catalog: LibraryCatalog = Depends(get_catalog),
    repo: SqliteCatalogRepository = Depends(get_repository),
) -> dict[str, str]:
    try:
        message = catalog.remove_copy_or_book(isbn)
        if isbn in catalog:
            repo.save_book(catalog[isbn])
        elif hasattr(repo, "delete_by_isbn"):
            repo.delete_by_isbn(isbn)
        if hasattr(repo, "increment_audit_count"):
            repo.increment_audit_count()
        return {"message": message}
    except BookNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
 