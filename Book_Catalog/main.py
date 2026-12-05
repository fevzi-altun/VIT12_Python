from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from catalog_core import BookAlreadyExistsError, BookNotFoundError, LibraryCatalog, NoCopiesAvailableError
from sqlite_repository import SqliteCatalogRepository

app = FastAPI(title="Book Catalog API")


class BookCreate(BaseModel):
    isbn: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    total_copies: int = Field(..., ge=1)


class BookResponse(BaseModel):
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int


def get_repository() -> SqliteCatalogRepository:
    return SqliteCatalogRepository.from_env()


def get_catalog(repo: SqliteCatalogRepository = Depends(get_repository)) -> LibraryCatalog:
    # LibraryCatalog sınıfınız repository alıyorsa:
    # return LibraryCatalog(repo)
    return LibraryCatalog(repo)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/books", response_model=list[BookResponse])
def list_books(catalog: LibraryCatalog = Depends(get_catalog)) -> list[BookResponse]:
    return [
        BookResponse(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            total_copies=book.total_copies,
            available_copies=book.available_copies,
        )
        for book in catalog.list_books()
    ]


@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def add_book(payload: BookCreate, catalog: LibraryCatalog = Depends(get_catalog)) -> BookResponse:
    try:
        book = catalog.add_book(
            isbn=payload.isbn,
            title=payload.title,
            author=payload.author,
            total_copies=payload.total_copies,
        )
    except BookAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    return BookResponse(
        isbn=book.isbn,
        title=book.title,
        author=book.author,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
    )


@app.post("/books/{isbn}/borrow", response_model=BookResponse)
def borrow_book(isbn: str, catalog: LibraryCatalog = Depends(get_catalog)) -> BookResponse:
    try:
        book = catalog.borrow_book(isbn)
    except BookNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except NoCopiesAvailableError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    return BookResponse(
        isbn=book.isbn,
        title=book.title,
        author=book.author,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
    )


@app.post("/books/{isbn}/return", response_model=BookResponse)
def return_book(isbn: str, catalog: LibraryCatalog = Depends(get_catalog)) -> BookResponse:
    try:
        book = catalog.return_book(isbn)
    except BookNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return BookResponse(
        isbn=book.isbn,
        title=book.title,
        author=book.author,
        total_copies=book.total_copies,
        available_copies=book.available_copies,
    )