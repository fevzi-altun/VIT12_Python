import json
import tempfile
import unittest
from pathlib import Path
from library import Library
from models import Book, Magazine, Novel, User
from storage import JSONStorage


class TestStorageIntegration(unittest.TestCase):
    def test_save_and_load_preserves_types_ids_and_relations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "library.json"
            storage = JSONStorage(path)

            lib = Library("City")
            novel = Novel("1984", "George Orwell", 1949, genre="Dystopian")
            mag = Magazine("Bilim ve Teknik", "TÜBİTAK", 2025, issue="688")
            user = User("ali", password="secret")

            lib.add_book(novel)
            lib.add_book(mag)
            lib.add_user(user)
            lib.borrow_book_by_id(user, novel.book_id)

            storage.save(lib)
            loaded = storage.load(default_name="Fallback")

            loaded_user = loaded.search_user("ali")
            loaded_novel = loaded.search_book_by_id(novel.book_id)
            loaded_mag = loaded.search_book_by_id(mag.book_id)

            self.assertIsNotNone(loaded_user)
            self.assertIsInstance(loaded_novel, Novel)
            self.assertIsInstance(loaded_mag, Magazine)
            self.assertTrue(loaded_novel.is_borrowed)
            self.assertEqual(loaded_novel.borrowed_by, "ali")
            self.assertEqual(loaded_user.borrowed_book_ids, [novel.book_id])

    def test_legacy_borrowed_books_migrated_to_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.json"
            book = Book("Dune", "Frank Herbert", 1965)
            user = User("ali", password="1234")
            payload = {
                "name": "Legacy Lib",
                "books": [book.to_dict()],
                "users": [
                    {
                        "name": user.name,
                        "password_hash": user.password_hash,
                        "borrowed_books": ["Dune"],
                    }
                ],
            }
            path.write_text(json.dumps(payload), encoding="utf-8")

            loaded = JSONStorage(path).load()
            loaded_book = loaded.search_book_by_id(book.book_id)
            loaded_user = loaded.search_user("ali")

            self.assertTrue(loaded_book.is_borrowed)
            self.assertEqual(loaded_book.borrowed_by, "ali")
            self.assertEqual(loaded_user.borrowed_book_ids, [book.book_id])


if __name__ == "__main__":
    unittest.main()
