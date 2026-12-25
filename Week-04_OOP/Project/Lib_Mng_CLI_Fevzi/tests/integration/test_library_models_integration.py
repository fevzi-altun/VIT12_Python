import unittest
from library import Library
from models import Book, Novel, User


class TestLibraryModelsIntegration(unittest.TestCase):
    def test_borrow_and_return_by_id_with_multiple_copies(self) -> None:
        lib = Library("City")
        copy_1 = Novel("1984", "George Orwell", 1949, genre="Dystopian")
        copy_2 = Book("1984", "George Orwell", 2003)
        u1 = User("ali", password="1234")
        u2 = User("ayse", password="5678")

        lib.add_book(copy_1)
        lib.add_book(copy_2)
        lib.add_user(u1)
        lib.add_user(u2)

        ok, _ = lib.borrow_book_by_id(u1, copy_1.book_id)
        self.assertTrue(ok)
        self.assertTrue(copy_1.is_borrowed)
        self.assertFalse(copy_2.is_borrowed)

        # Ikinci kullanici ayni kopyayi alamaz ve iade edemez
        self.assertFalse(lib.borrow_book_by_id(u2, copy_1.book_id)[0])
        self.assertFalse(lib.return_book_by_id(u2, copy_1.book_id)[0])

        # Diger kopyayi alabilir
        self.assertTrue(lib.borrow_book_by_id(u2, copy_2.book_id)[0])

        # Sahibi iade edince tekrar musait olur
        self.assertTrue(lib.return_book_by_id(u1, copy_1.book_id)[0])
        self.assertFalse(copy_1.is_borrowed)
        self.assertEqual(lib.get_borrowed_books_for_user(u1), [])


if __name__ == "__main__":
    unittest.main()
