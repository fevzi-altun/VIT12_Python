import unittest
from models import Book, User


class TestUserUnit(unittest.TestCase):
    def setUp(self) -> None:
        self.user = User("  ali  ", password="secret")
        self.book_a = Book("1984", "George Orwell", 1949)
        self.book_b = Book("Dune", "Frank Herbert", 1965)

    def test_initialization_and_password_verification(self) -> None:
        self.assertEqual(self.user.name, "ali")
        self.assertEqual(self.user.borrowed_book_ids, [])
        self.assertIn("$", self.user.password_hash)
        self.assertTrue(self.user.check_password("secret"))
        self.assertFalse(self.user.check_password("wrong"))
        self.assertFalse(self.user.check_password(""))

    def test_borrow_and_return_lifecycle(self) -> None:
        self.assertTrue(self.user.borrow_book(self.book_a))
        self.assertIn(self.book_a.book_id, self.user.borrowed_book_ids)
        self.assertTrue(self.book_a.is_borrowed)
        self.assertEqual(self.book_a.borrowed_by, "ali")

        # Zaten odunc alinmis kitap tekrar alinamamali
        self.assertFalse(self.user.borrow_book(self.book_a))

        # Kullanicida olmayan kitabi iade edememeli
        self.assertFalse(self.user.return_book(self.book_b))

        # Sahibi iade edince durum temizlenmeli
        self.assertTrue(self.user.return_book(self.book_a))
        self.assertNotIn(self.book_a.book_id, self.user.borrowed_book_ids)
        self.assertFalse(self.book_a.is_borrowed)
        self.assertIsNone(self.book_a.borrowed_by)

    def test_return_preserves_other_owner_flag(self) -> None:
        self.book_a.is_borrowed = True
        self.book_a.borrowed_by = "ayse"
        self.user.borrowed_book_ids.append(self.book_a.book_id)

        self.assertTrue(self.user.return_book(self.book_a))
        self.assertTrue(self.book_a.is_borrowed)
        self.assertEqual(self.book_a.borrowed_by, "ayse")

    def test_show_borrowed_book_ids_returns_defensive_copy(self) -> None:
        self.user.borrow_book(self.book_a)
        copy = self.user.show_borrowed_book_ids()
        copy.append("BK-MUTATED")
        self.assertEqual(self.user.borrowed_book_ids, [self.book_a.book_id])

    def test_serialization_roundtrip(self) -> None:
        self.user.borrow_book(self.book_a)
        payload = self.user.to_dict()
        restored = User.from_dict(payload)

        self.assertEqual(restored.name, "ali")
        self.assertTrue(restored.check_password("secret"))
        self.assertEqual(restored.borrowed_book_ids, [self.book_a.book_id])


if __name__ == "__main__":
    unittest.main()
