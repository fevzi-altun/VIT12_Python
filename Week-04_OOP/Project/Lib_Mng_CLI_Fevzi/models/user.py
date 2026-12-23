class User:
    def __init__(self, name: str,  password: str, borrowed_books: list = None, email: str = None):
        self.name = name
        self.email = email
        self.borrowed_books = borrowed_books if borrowed_books is not None else []
    def borrow_book(self, book):
        if not self.name:
            print("User name cannot be empty.")
            return
        if book.isborrowed:
            print(f"{book.title} is already borrowed by {book.borrowed_by}.")
        else:
            book.borrow(self.name)
            self.borrowed_books.append(book)

    def return_book(self, book):
        if not self.name:
            print("User name cannot be empty.")
            return
        if book in self.borrowed_books:
            book.return_book()
            self.borrowed_books.remove(book)
        else:
            print(f"{self.name} has not borrowed {book.title}.")

    def show_borrowed_books(self):
        if not self.borrowed_books:
            print(f"{self.name} has not borrowed any books.")
        else:
            print(f"{self.name} has borrowed the following books:")
            for book in self.borrowed_books:
                print(f"- {book.title} by {book.author}")