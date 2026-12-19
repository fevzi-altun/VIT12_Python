"""Core operations for managing the in-memory book collection."""
from datetime import datetime
from library_app import api_lookup

def _prompt_year(suggested_year=None):
    """Prompt the user for a valid integer publication year."""
    current_year = datetime.now().year
    prompt_text = (
        f"Year [{suggested_year}]: " if suggested_year is not None else "Year: "
    )

    while True:
        raw_year = input(prompt_text).strip()
        if not raw_year and suggested_year is not None:
            return suggested_year

        try:
            year = int(raw_year)
            if year < 0:
                print("Please enter a non-negative year.")
                continue
            if year > current_year:
                print(
                    f"Year cannot be in the future (must be {current_year} or earlier)."
                )
                continue
            return year
        except ValueError:
            print("Invalid year. Please enter a number (e.g., 1965).")

def _prompt_required_text(label, suggested=None):
    """Prompt until a non-empty value is entered (or accept API suggestion)."""
    prompt = f"{label} [{suggested}]: " if suggested else f"{label}: "
    while True:
        value = input(prompt).strip()
        if value:
            return value
        if suggested:
            return suggested
        print(f"{label} cannot be empty. Please enter a value.")


def _prompt_year(suggested_year=None):
    """Prompt the user for a valid integer publication year."""
    current_year = datetime.now().year
    prompt = f"Year [{suggested_year}]: " if suggested_year is not None else "Year: "

    while True:
        raw_year = input(prompt).strip()
        if not raw_year and suggested_year is not None:
            return suggested_year

        try:
            year = int(raw_year)
            if year < 0:
                print("Please enter a non-negative year.")
                continue
            if year > current_year:
                print(
                    f"Year cannot be in the future (must be {current_year} or earlier)."
                )
                continue
            return year
        except ValueError:
            print("Invalid year. Please enter a number (e.g., 1965).")


def add_book(books):
    """Prompt the user for book details and append to the library."""
    query_title = _prompt_required_text("Title")

    print("Looking up book details online...")
    suggestion = api_lookup.lookup_book(query_title)

    suggested_title = (suggestion.get("title") or "").strip() if suggestion else ""
    suggested_author = (suggestion.get("author") or "").strip() if suggestion else ""
    suggested_year = suggestion.get("year") if suggestion else None
    suggested_genre = (suggestion.get("genre") or "").strip() if suggestion else ""

    if suggestion:
        print(
            f"Found online -> Title: {suggested_title or query_title}, "
            f"Author: {suggested_author or 'N/A'}, "
            f"Year: {suggested_year if suggested_year is not None else 'N/A'} "
            "(press Enter to accept)"
        )

    # Kitabın adını da öneri olarak sor; Enter basılırsa API'nin bulduğu ad kaydedilir
    title = _prompt_required_text("Title", suggested=suggested_title or query_title)
    author = _prompt_required_text("Author", suggested=suggested_author or None)
    year = _prompt_year(suggested_year)

    if suggested_genre:
        raw_genre = input(f"Genre [{suggested_genre}]: ").strip()
        genre = raw_genre or suggested_genre
    else:
        genre = input("Genre: ").strip() or "General"

    book = {
        "title": title,
        "author": author,
        "year": year,
        "genre": genre,
    }
    books.append(book)
    print("Book added and saved!")
    return book


def search_books(books):
    """Search books by title or author (case-insensitive)."""
    if not books:
        print("\nYour library is empty. Nothing to search.")
        return

    term = input("Search by title or author: ").strip()
    if not term:
        print("Search term cannot be empty.")
        return

    needle = term.lower()
    matches = [
        book
        for book in books
        if needle in str(book.get("title", "")).lower()
        or needle in str(book.get("author", "")).lower()
    ]

    if not matches:
        print(f"No books found matching '{term}'.")
        return

    print(f"\n--- Search Results for '{term}' ({len(matches)}) ---")
    for book in matches:
        title = str(book.get("title", ""))
        author = str(book.get("author", ""))
        year = str(book.get("year", ""))
        genre = str(book.get("genre", ""))
        print(f"{title:<25} {author:<25} {year:<6} {genre}")

def view_books(books):
    """Display all books in a readable, aligned format."""
    if not books:
        print("\nYour library is currently empty.")
        return

    count = len(books)
    label = "book" if count == 1 else "books"
    print(f"\n{"=" * 28} Your Library ({count} {label}) {"=" * 28}")
    print(f"{'Title':<30} {'Author':<30} {'Year':<6} {'Genre'}")
    print("=" * 80)
    for book in books:
        title = str(book.get("title", ""))
        author = str(book.get("author", ""))
        year = str(book.get("year", ""))
        genre = str(book.get("genre", ""))
        print(f"{title:<30} {author:<30} {year:<6} {genre}")
    print("=" * 80)
def delete_book(books):
    """Delete a book matching the given title."""
    if not books:
        print("\nYour library is empty. Nothing to delete.")
        return

    target_title = input("Enter the title of the book to delete: ").strip()
    if not target_title:
        print("Please enter a title.")
        return

    target_lower = target_title.lower()
    for index, book in enumerate(books):
        if str(book.get("title", "")).lower() == target_lower:
            removed = books.pop(index)
            print(f"Deleted '{removed.get('title', target_title)}'.")
            return True

    print(f"No book found with title '{target_title}'.")
    return False


