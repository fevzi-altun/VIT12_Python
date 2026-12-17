"""Core operations for managing the in-memory book collection."""


def _prompt_year():
    """Prompt the user for a valid integer publication year."""
    while True:
        raw_year = input("Year: ").strip()
        try:
            year = int(raw_year)
            if year < 0:
                print("Please enter a non-negative year.")
                continue
            return year
        except ValueError:
            print("Invalid year. Please enter a number (e.g., 1965).")


def add_book(books):
    """Prompt the user for book details and append to the library."""
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    year = _prompt_year()
    genre = input("Genre: ").strip()

    if not title:
        title = "Untitled"
    if not author:
        author = "Unknown"
    if not genre:
        genre = "General"

    book = {
        "title": title,
        "author": author,
        "year": year,
        "genre": genre,
    }
    books.append(book)
    print("Book added and saved!")
    return book



def view_books(books):
    """Display all books in a readable, aligned format."""
    # TODO: Handle empty library case
    pass


def search_books(books):
    """Search books by title or author (case-insensitive)."""
    # TODO: Match search term against title and author
    pass


def delete_book(books):
    """Delete a book matching the given title."""
    # TODO: Inform the user if no matching book is found
    pass
