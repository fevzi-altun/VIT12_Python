import tempfile
import unittest
from pathlib import Path

from library import Library
from models.book import Book
from models.magazine import Magazine
from models.novel import Novel
from models.user import User
from storage import JSONStorage


class TestLibraryIntegration(unittest.TestCase):
    def test_borrow_return_and_persistence(self) -> None:
        lib = Library("Test Lib")
        novel = Novel("1984", "Orwell", 1949, "Dystopian")
        mag = Magazine("Science", "Team", 2025, "Vol 12")
        user = User("ali", "secret")

        self.assertTrue(lib.add_book(novel)[0])
        self.assertTrue(lib.add_book(mag)[0])
        self.assertTrue(lib.add_user(user)[0])

        logged_in = lib.login("ali", "secret")
        self.assertIsNotNone(logged_in)

        ok, _ = lib.borrow_book(user, "1984")
        self.assertTrue(ok)
        self.assertTrue(novel.is_borrowed)
        self.assertEqual(user.list_borrowed_books(), ["1984"])

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "library.json"
            storage = JSONStorage(path)
            storage.save(lib)

            loaded = storage.load()
            loaded_user = loaded.login("ali", "secret")
            self.assertIsNotNone(loaded_user)
            self.assertEqual(loaded_user.list_borrowed_books(), ["1984"])
            loaded_book = loaded.search_book("1984")
            self.assertIsInstance(loaded_book, Novel)
            self.assertTrue(loaded_book.is_borrowed)
            self.assertEqual(loaded_book.borrowed_by, "ali")

            ok_ret, _ = loaded.return_book(loaded_user, "1984")
            self.assertTrue(ok_ret)
            self.assertFalse(loaded_book.is_borrowed)
            self.assertEqual(loaded_user.list_borrowed_books(), [])


if __name__ == "__main__":
    unittest.main()