import unittest
from library import Library
from models import Book, Magazine, Novel, User


class TestLibraryUnit(unittest.TestCase):
    def setUp(self) -> None:
        self.lib = Library("  Central Library  ")
        self.book = Book("Clean Code", "Robert C. Martin", 2008)
        self.novel = Novel("1984", "George Orwell", 1949, genre="Dystopian")
        self.magazine = Magazine("Bilim ve Teknik", "TÜBİTAK", 2025, issue="688")
        self.user = User("Ali", password="1234")

    def test_add_and_duplicate_book_id_rejected(self) -> None:
        self.assertTrue(self.lib.add_book(self.book)[0])
        duplicate_same_id = Book(
            "Other", "Author", 2020, book_id=self.book.book_id
        )
        ok, msg = self.lib.add_book(duplicate_same_id)
        self.assertFalse(ok)
        self.assertIn("already exists", msg)

    def test_add_and_search_user_case_insensitive(self) -> None:
        self.assertTrue(self.lib.add_user(self.user)[0])
        self.assertFalse(self.lib.add_user(User("  ali ", password="9999"))[0])
        self.assertIs(self.lib.search_user("ALI"), self.user)
        self.assertIsNone(self.lib.search_user("unknown"))

    def test_search_books_by_id_and_title(self) -> None:
        copy_1 = Book("1984", "George Orwell", 2003)
        copy_2 = Novel("1984", "George Orwell", 1949, genre="Dystopian")
        self.lib.add_book(copy_1)
        self.lib.add_book(copy_2)

        self.assertIs(self.lib.search_book_by_id(copy_1.book_id.lower()), copy_1)
        matches = self.lib.search_books_by_title("  1984 ")
        self.assertEqual(len(matches), 2)

    def test_show_books_grouped(self) -> None:
        self.lib.add_book(self.book)
        self.lib.add_book(self.novel)
        self.lib.add_book(self.magazine)

        groups = self.lib.show_books_grouped()
        self.assertEqual(len(groups["Novels"]), 1)
        self.assertEqual(len(groups["Magazines"]), 1)
        self.assertEqual(len(groups["Books"]), 1)


if __name__ == "__main__":
    unittest.main()
