import unittest
from models import Book, Magazine, Novel


class TestBookUnit(unittest.TestCase):
    def setUp(self) -> None:
        self.book = Book("Clean Code", "Robert C. Martin", 2008)
        self.novel = Novel("1984", "George Orwell", 1949, genre="Dystopian")
        self.magazine = Magazine("Bilim ve Teknik", "TÜBİTAK", 2025, issue="688")

    def test_prefixed_ids_and_uniqueness(self) -> None:
        self.assertTrue(self.book.book_id.startswith("BK-"))
        self.assertTrue(self.novel.book_id.startswith("NV-"))
        self.assertTrue(self.magazine.book_id.startswith("MG-"))

        duplicate = Book("Clean Code", "Robert C. Martin", 2008)
        self.assertNotEqual(self.book.book_id, duplicate.book_id)

    def test_whitespace_normalization_and_defaults(self) -> None:
        novel = Novel("  Dune  ", "  Frank Herbert ", "1965", genre="  Sci-Fi  ")
        self.assertEqual(novel.title, "Dune")
        self.assertEqual(novel.author, "Frank Herbert")
        self.assertEqual(novel.publication_year, 1965)
        self.assertEqual(novel.genre, "Sci-Fi")
        self.assertFalse(novel.is_borrowed)
        self.assertIsNone(novel.borrowed_by)

    def test_show_info_contains_fields_and_status(self) -> None:
        self.assertIn("Available", self.book.show_info())
        self.assertIn("Genre: Dystopian", self.novel.show_info())
        self.assertIn("Issue: 688", self.magazine.show_info())

        self.book.is_borrowed = True
        self.book.borrowed_by = "ali"
        self.assertIn("Borrowed by ali", self.book.show_info())

    def test_serialization_roundtrip_and_legacy_isborrowed(self) -> None:
        for obj, expected_cls in [
            (self.book, Book),
            (self.novel, Novel),
            (self.magazine, Magazine),
        ]:
            with self.subTest(cls=expected_cls.__name__):
                payload = obj.to_dict()
                restored = Book.from_dict(payload)
                self.assertIsInstance(restored, expected_cls)
                self.assertEqual(restored.book_id, obj.book_id)
                self.assertEqual(restored.title, obj.title)
                self.assertEqual(restored.author, obj.author)
                self.assertEqual(restored.publication_year, obj.publication_year)

        legacy_payload = {
            "type": "Book",
            "book_id": "BK-LEGACY01",
            "title": "Legacy",
            "author": "Author",
            "publication_year": 2000,
            "isborrowed": True,
            "borrowed_by": "ali",
        }
        legacy = Book.from_dict(legacy_payload)
        self.assertTrue(legacy.is_borrowed)
        self.assertEqual(legacy.borrowed_by, "ali")


if __name__ == "__main__":
    unittest.main()
