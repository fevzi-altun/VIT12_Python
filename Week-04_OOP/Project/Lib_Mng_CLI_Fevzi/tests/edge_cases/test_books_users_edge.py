import unittest
from library import Library
from models import Book, User


class TestBooksUsersEdgeCases(unittest.TestCase):
    def test_empty_library_and_invalid_search_inputs(self) -> None:
        lib = Library("Empty")
        self.assertEqual(lib.show_books_grouped(), {"Novels": [], "Magazines": [], "Books": []})
        self.assertEqual(lib.search_books_by_title(""), [])
        self.assertEqual(lib.search_books_by_title(None), [])  # type: ignore[arg-type]
        self.assertIsNone(lib.search_book_by_id(None))  # type: ignore[arg-type]
        self.assertIsNone(lib.search_user(None))  # type: ignore[arg-type]

    def test_user_requires_password_or_hash(self) -> None:
        with self.assertRaises(ValueError):
            User("ali")

    def test_malformed_password_hash_returns_false(self) -> None:
        user = User("ali", password_hash="not-a-valid-hash")
        self.assertFalse(user.check_password("1234"))

    def test_borrow_and_return_missing_book_id(self) -> None:
        lib = Library("Test")
        user = User("ali", password="1234")
        lib.add_user(user)
        self.assertFalse(lib.borrow_book_by_id(user, "BK-MISSING")[0])
        self.assertFalse(lib.return_book_by_id(user, "BK-MISSING")[0])

    def test_restore_relationships_drops_dangling_ids_and_repairs_owner(self) -> None:
        from storage import JSONStorage
        import tempfile
        from pathlib import Path
        import json

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dangling.json"
            book = Book("1984", "George Orwell", 1949, is_borrowed=True, borrowed_by="ali")
            user = User("ali", password="1234", borrowed_book_ids=["BK-GHOST", book.book_id])
            payload = {
                "name": "Test",
                "books": [book.to_dict()],
                "users": [user.to_dict()],
            }
            path.write_text(json.dumps(payload), encoding="utf-8")

            loaded = JSONStorage(path).load()
            loaded_user = loaded.search_user("ali")
            self.assertEqual(loaded_user.borrowed_book_ids, [book.book_id])
            self.assertTrue(loaded.search_book_by_id(book.book_id).is_borrowed)


if __name__ == "__main__":
    unittest.main()
