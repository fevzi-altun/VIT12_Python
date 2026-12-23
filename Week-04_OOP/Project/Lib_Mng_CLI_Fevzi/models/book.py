class Book:
    def __init__(self, title: str, author: str, publication_year: int, 
                 isborrowed: bool, borrowed_by: str = None):
        self.title = title
        self.author = author
        self.publication_year = publication_year
        self.isborrowed = isborrowed
        self.borrowed_by = borrowed_by

    def show_info(self):
        """Return a formatted string with book details and availability."""

        status = f"Borrowed by {self.borrowed_by}" if self.is_borrowed else "Available"
        print("Book Information :")
        print("------------------")
        print(f"Title           : {self.title}")
        print(f"Author: {self.author}")
        print(f"Publication Year: {self.publication_year}")
        print(f"Status          : {status}")
    
    def borrow(self, user: str):
        """
        Mark the book as borrowed by the given user if it is available.
        """

        if not user:
            print("User name cannot be empty.")
            return
        if self.isborrowed:
            print(f"{self.title} is already borrowed by {self.borrowed_by}.")
        else:
            self.isborrowed = True
            self.borrowed_by = user.name if hasattr(user, "name") else str(user)
            print(f"{self.title} has been borrowed by {user}.")
       
    def return_book(self):
        """ Mark the book as returned if it is currently borrowed.
        """
        if self.isborrowed:
            print(f"{self.title} has been returned by {self.borrowed_by}.")
            self.isborrowed = False
            self.borrowed_by = None
            return True
        else:
            print(f"{self.title} is not currently borrowed.")
            return False
        
    def to_dict(self):
        """Serialize the book object to a dictionary for JSON storage."""
        return {
            "title": self.title,
            "author": self.author,
            "publication_year": self.publication_year,
            "isborrowed": self.isborrowed,
            "borrowed_by": self.borrowed_by
        }
    
class Novel(Book):
    """Subclass representing a novel with an additional genre attribute."""

    def __init__(self, title: str, author: str, publication_year: int, 
                 isborrowed: bool, borrowed_by: str | None = None, genre: str = None):
        super().__init__(title, author, publication_year, isborrowed, borrowed_by)
        self.genre = genre

    def show_info(self):
        base_info = super().show_info()
        return f"{base_info} | Genre: {self.genre}"
    
        #print(f"Genre: {self.genre}")

    def to_dict(self):
        data = super().to_dict()
        data["genre"] = self.genre
        return data
    
class Magazine(Book):
    def __init__(self, title: str, author: str, publication_year: int, 
                 isborrowed: bool, borrowed_by: str | None = None, 
                 issue: int = None):
        super().__init__(title, author, publication_year, isborrowed, borrowed_by)
        self.issue = issue

    def show_info(self):
        super().show_info()
        print(f"Issue Number: {self.issue}")
        
    def to_dict(self):
        data = super().to_dict()
        data["issue"] = self.issue
        return data
