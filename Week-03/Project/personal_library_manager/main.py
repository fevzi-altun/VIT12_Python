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


def main():
    """Run the main application loop."""
    # TODO: Load library on startup and save after every change
    pass


if __name__ == "__main__":
    main()
