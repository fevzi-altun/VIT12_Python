from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from catalog_core import (
    Book,
    BookNotFoundError,
    InvalidCatalogOperationError,
    LibraryCatalog,
    NoCopiesAvailableError,
)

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
  total_copies: int = Field(
      default=1, ge=1, description="Total number of copies"
  )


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


# --- Catalog Singleton & Dependency ---


def _create_initial_catalog() -> LibraryCatalog:
  catalog = LibraryCatalog()
  catalog["B101"] = Book(
      isbn="B101",
      title="Python Fundamentals",
      author="Guido van Rossum",
      total_copies=2,
  )
  catalog["B102"] = Book(
      isbn="B102",
      title="Clean Code",
      author="Robert C. Martin",
      total_copies=1,
  )
  return catalog


_catalog_instance = _create_initial_catalog()


def get_catalog() -> LibraryCatalog:
  return _catalog_instance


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


@app.get("/health")
def health_check() -> dict[str, str]:
  return {"status": "ok"}


@app.get("/summary", response_model=CatalogSummaryResponse)
def get_summary(
    catalog: LibraryCatalog = Depends(get_catalog),
) -> CatalogSummaryResponse:
  return CatalogSummaryResponse(
      total_books=catalog.total_books,
      total_available_copies=catalog.total_available_copies,
      total_borrowed_copies=catalog.total_borrowed_copies,
      audit_count=catalog.audit_count,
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
    payload: BookCreateRequest, catalog: LibraryCatalog = Depends(get_catalog)
) -> BookResponse:
  try:
    book = Book(
        isbn=payload.isbn,
        title=payload.title,
        author=payload.author,
        total_copies=payload.total_copies,
    )
    catalog[payload.isbn] = book
    return _to_book_response(book)
  except InvalidCatalogOperationError as exc:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
    ) from exc


@app.post("/books/{isbn}/borrow", response_model=ActionResponse)
def borrow_book(
    isbn: str, catalog: LibraryCatalog = Depends(get_catalog)
) -> ActionResponse:
  try:
    message = catalog.borrow_book(isbn)
    return ActionResponse(message=message, book=_to_book_response(catalog[isbn]))
  except BookNotFoundError as exc:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
    ) from exc
  except NoCopiesAvailableError as exc:
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT, detail=str(exc)
    ) from exc


@app.post("/books/{isbn}/return", response_model=ActionResponse)
def return_book(
    isbn: str, catalog: LibraryCatalog = Depends(get_catalog)
) -> ActionResponse:
  try:
    message = catalog.return_book(isbn)
    return ActionResponse(message=message, book=_to_book_response(catalog[isbn]))
  except BookNotFoundError as exc:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
    ) from exc
  except InvalidCatalogOperationError as exc:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
    ) from exc


@app.delete("/books/{isbn}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    isbn: str, catalog: LibraryCatalog = Depends(get_catalog)
) -> None:
  try:
    del catalog[isbn]
  except BookNotFoundError as exc:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
    ) from exc