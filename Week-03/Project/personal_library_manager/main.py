"""Entry point for the Personal Library Manager CLI."""

from library_app import file_handler, book_operations

DATA_FILE = "data/library.json"


def main_menu():
    """Print the main menu and return the user's choice."""
    print("\n===== Personal Library Manager =====")
    print("1. Add a book")
    print("2. View all books")
    print("3. Search books")
    print("4. Delete a book")
    print("5. Export to CSV")
    print("6. Import from CSV")
    print("7. Exit")
    return input("Choose an option: ").strip()

def _handle_export(books):
    """Prompt for a CSV file path and export the library."""
    if not books:
        print("Your library is empty. Nothing to export.")
        return

    filepath = input("Enter CSV export file path (e.g., data/library_export.csv): ").strip()
    if not filepath:
        print("File path cannot be empty.")
        return

    if file_handler.export_to_csv(books, filepath):
        print(f"Library exported to '{filepath}'.")

def _handle_import(books):
    """Prompt for a CSV file path and import valid books into the library."""
    filepath = input("Enter CSV file path to import: ").strip()
    if not filepath:
        print("File path cannot be empty.")
        return

    imported = file_handler.import_from_csv(filepath)
    if not imported:
        print("No books imported.")
        return False

    books.extend(imported)
    print(f"Imported {len(imported)} book(s) and saved!")
    return True

def main():
    """Run the main application loop."""
    books = file_handler.load_library(DATA_FILE)
    file_handler.save_library(DATA_FILE, books)

    while True:
        choice = main_menu()

        if choice == "1":
            book_operations.add_book(books)
            file_handler.save_library(DATA_FILE, books)
        elif choice == "2":
            book_operations.view_books(books)
        elif choice == "3":
            book_operations.search_books(books)
        elif choice == "4":
            if book_operations.delete_book(books):
                file_handler.save_library(DATA_FILE, books)
        elif choice == "5":
            _handle_export(books)
        elif choice == "6":
            if _handle_import(books):
                file_handler.save_library(DATA_FILE, books)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose a number from 1 to 7.")


if __name__ == "__main__":
    main()
