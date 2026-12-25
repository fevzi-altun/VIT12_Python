from __future__ import annotations

from library import Library
from models.book import Book, Magazine, Novel
from models.user import User
from storage import JSONStorage

DATA_FILE = "data/library.json"

def seed_library(library: Library) -> None:
    if library.books:
        return

    samples: list[Book] = [
        # --- Books (5) ---
        Book("Clean Code", "Robert C. Martin", 2008),
        Book("Clean Code", "Robert C. Martin", 2008),  # birebir tekrarlayan kopya
        Book("1984", "George Orwell", 2003),          # aynı isim, farklı yıl/tür
        Book("Atomic Habits", "James Clear", 2018),
        Book("Sapiens", "Yuval Noah Harari", 2011),

        # --- Novels (5) ---
        Novel("1984", "George Orwell", 1949, genre="Dystopian"),
        Novel("1984", "George Orwell", 1949, genre="Dystopian"),  # birebir tekrarlayan kopya
        Novel("Suç ve Ceza", "Fyodor Dostoyevski", 1866, genre="Classic"),
        Novel("Dune", "Frank Herbert", 1965, genre="Sci-Fi"),
        Novel("Dune", "Frank Herbert", 1984, genre="Sci-Fi"),     # aynı isim, farklı baskı yılı

        # --- Magazines (5) ---
        Magazine("Bilim ve Teknik", "TÜBİTAK", 2025, issue="688"),
        Magazine("Bilim ve Teknik", "TÜBİTAK", 2025, issue="688"),  # birebir tekrarlayan kopya
        Magazine("National Geographic", "NGS", 2024, issue="04"),
        Magazine("Kafa", "Kafa Dergi", 2023, issue="91"),
        Magazine("Atlas", "Atlas Tarih", 2024, issue="57"),
    ]
    for book in samples:
        library.add_book(book)


def select_book_from_matches(matches: list[Book], prompt_label: str = "Select") -> Book | None:
    if not matches:
        print("No matching books found.")
        return None
    if len(matches) == 1:
        return matches[0]

    print("\nMultiple books found:")
    print(f"{'Index':<6}{'Title':<25}{'Author':<25}{'Year':<6}{'Status':14}")
    print("-" * 80)
    for index, book in enumerate(matches, start=1):
        print(f"{index}.    {book.show_info()}")

    while True:
        choice = input(f"{prompt_label} (1-{len(matches)}, 0 to cancel): ").strip()
        if choice == "0":
            return None
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(matches):
                return matches[idx]
        print("Invalid selection.")


def print_grouped_inventory(library: Library) -> None:
    groups = library.show_books_grouped()
    has_any = False
    for group_name, items in groups.items():
        print(f"\n--- {group_name} ---")
        if not items:
            print("  (empty)")
            continue
        has_any = True
        print(f"{'Index':<6}{'Title':<25}{'Author':<25}{'Year':<6}{'Status':14}")
        for index, info in enumerate(items, start=1):
            print(f"{index}.    {info}")
    if not has_any:
        print("\nInventory is empty.")


def prompt_int(message: str) -> int | None:
    raw = input(message).strip()
    if not raw.isdigit():
        print("Please enter a valid number.")
        return None
    return int(raw)


def authenticate_user(library: Library) -> User | None:
    while True:
        print("\n1. Login")
        print("2. Register")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "0":
            return None

        if choice == "1":
            name = input("Username: ").strip()
            password = input("Password: ").strip()
            user = library.search_user(name)
            if user is None or not user.check_password(password):
                print("Invalid username or password.")
                continue
            print(f"Welcome back, {user.name}!")
            return user

        if choice == "2":
            name = input("New username: ").strip()
            password = input("Password: ").strip()
            if not name or not password:
                print("Username and password cannot be empty.")
                continue
            user = User(name=name, password=password)
            ok, message = library.add_user(user)
            print(message)
            if ok:
                return user

        else:
            print("Invalid option.")


def add_book(library: Library, storage: JSONStorage) -> None:
    print("\nBook type:")
    print("1. Book")
    print("2. Novel")
    print("3. Magazine")
    book_type = input("Select type: ").strip()

    title = input("Title: ").strip()
    author = input("Author: ").strip()
    year = prompt_int("Publication year: ")
    if year is None or not title or not author:
        print("Invalid book details.")
        return

    if book_type == "2":
        genre = input("Genre (optional): ").strip() or None
        book: Book = Novel(title=title, author=author, publication_year=year, genre=genre)
    elif book_type == "3":
        issue = input("Issue (optional): ").strip() or None
        book = Magazine(title=title, author=author, publication_year=year, issue=issue)
    elif book_type == "1":
        book = Book(title=title, author=author, publication_year=year)
    else:
        print("Invalid book type.")
        return

    ok, message = library.add_book(book)
    print(message)
    if ok:
        storage.save(library)


def borrow_book_flow(library: Library, user: User, storage: JSONStorage) -> None:
    title = input("Enter book title to borrow: ").strip()
    matches = library.search_books_by_title(title)
    selected = select_book_from_matches(matches, prompt_label="Select a book to borrow")
    if selected is None:
        return

    ok, message = library.borrow_book_by_id(user, selected.book_id)
    print(message)
    if ok:
        storage.save(library)


def return_book_flow(library: Library, user: User, storage: JSONStorage) -> None:
    borrowed_books = library.get_borrowed_books_for_user(user)
    if not borrowed_books:
        print("You have no borrowed books.")
        return

    title = input("Filter by title (or press Enter to list all borrowed): ").strip()
    if title:
        matches = [
            b for b in borrowed_books
            if b.title.strip().lower() == title.lower()
        ]
    else:
        matches = borrowed_books

    selected = select_book_from_matches(matches, prompt_label="Select a book to return")
    if selected is None:
        return

    ok, message = library.return_book_by_id(user, selected.book_id)
    print(message)
    if ok:
        storage.save(library)


def show_my_borrowed_books(library: Library, user: User) -> None:
    borrowed_books = library.get_borrowed_books_for_user(user)
    if not borrowed_books:
        print("You have no borrowed books.")
        return

    print("\nYour borrowed books:")
    print(f"{'Index':<6}{'Title':<25}{'Author':<25}{'Year':<6}{'Status':<14}")
    for index, book in enumerate(borrowed_books, start=1):
        print(f"{index}.    {book.show_info()}")


def run() -> None:
    storage = JSONStorage(DATA_FILE)
    file_existed = storage.file_path.exists()
    library = storage.load(default_name="TEAM-3 Library")
    if not file_existed:
        seed_library(library)
        storage.save(library)

    user = authenticate_user(library)
    if user is None:
        storage.save(library)
        return
    
    while True:
        print(f"\n=== {library.name} ({user.name}) ===")
        print("1. List all books (grouped)")
        print("2. Add a book")
        print("3. Borrow a book")
        print("4. Return a book")
        print("5. My borrowed books")
        print("0. Save & Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            print_grouped_inventory(library)
        elif choice == "2":
            add_book(library, storage)
        elif choice == "3":
            borrow_book_flow(library, user, storage)
        elif choice == "4":
            return_book_flow(library, user, storage)
        elif choice == "5":
            show_my_borrowed_books(library, user)
        elif choice == "0":
            storage.save(library)
            print("Saved. Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    run()
    