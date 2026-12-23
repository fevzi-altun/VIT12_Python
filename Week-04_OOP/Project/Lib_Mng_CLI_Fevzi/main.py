"""
CLI Akışı)
Tüm print() ve input() çağrılarını burada tutarak çekirdek sınıfları temiz bırakır:
"""

from __future__ import annotations

from library import Library, LibraryStorageError
from models.book import Book, Novel, Magazine
from models.user import User
from storage import JSONStorage

DATA_FILE = "data/library.json"


def seed_sample_books(library: Library) -> None:
    """Populate initial books only when the library is empty."""
    if library.books:
        return
    library.add_book(Novel("1984", "George Orwell", 1949, "Dystopian"))
    library.add_book(Novel("Dune", "Frank Herbert", 1965, "Sci-Fi"))
    library.add_book(Magazine("National Geographic", "Editorial", 2025, "Issue 104"))
    library.add_book(Book("Clean Code", "Robert C. Martin", 2008))


def auth_menu(library: Library) -> User | None:
    while True:
        print("\n=== Library Login ===")
        print("1 - Login")
        print("2 - Create account")
        print("0 - Exit")
        choice = input("Select an option: ").strip()

        if choice == "1":
            name = input("Username: ").strip()
            password = input("Password: ")
            user = library.login(name, password)
            if user:
                print(f"Welcome back, {user.name}!")
                return user
            print("Invalid credentials.")
        elif choice == "2":
            name = input("New username: ").strip()
            password = input("New password: ")
            if not name or not password:
                print("Username and password cannot be empty.")
                continue
            user = User(name=name, password=password)
            ok, msg = library.add_user(user)
            print(msg)
            if ok:
                return user
        elif choice == "0":
            return None
        else:
            print("Invalid selection.")


def library_menu(library: Library, user: User, storage: JSONStorage) -> None:
    while True:
        print(f"\n=== {library.name} ({user.name}) ===")
        print("1 - List all books")
        print("2 - Borrow a book")
        print("3 - Return a book")
        print("4 - Show my borrowed books")
        print("5 - Save and exit")
        choice = input("Select an option: ").strip()

        if choice == "1":
            lines = library.show_all_books()
            if not lines:
                print("No books in the library.")
            else:
                for line in lines:
                    print(line)
        elif choice == "2":
            title = input("Book title to borrow: ").strip()
            ok, msg = library.borrow_book(user, title)
            print(msg)
        elif choice == "3":
            title = input("Book title to return: ").strip()
            ok, msg = library.return_book(user, title)
            print(msg)
        elif choice == "4":
            borrowed = user.list_borrowed_books()
            if not borrowed:
                print("You have no borrowed books.")
            else:
                print("Borrowed books:")
                for title in borrowed:
                    print(f"- {title}")
        elif choice == "5":
            try:
                storage.save(library)
                print("Saved successfully. Goodbye!")
            except LibraryStorageError as exc:
                print(f"Save error: {exc}")
            break
        else:
            print("Invalid selection.")


def main() -> None:
    storage = JSONStorage(DATA_FILE)
    try:
        library = storage.load(default_name="City Library")
    except LibraryStorageError as exc:
        print(f"Warning: {exc}. Starting with an empty library.")
        library = Library(name="City Library")

    seed_sample_books(library)

    current_user = auth_menu(library)
    if current_user is None:
        try:
            storage.save(library)
        except LibraryStorageError:
            pass
        return

    library_menu(library, current_user, storage)


if __name__ == "__main__":
    main()