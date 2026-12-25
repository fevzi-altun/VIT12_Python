import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
import main
from library import Library
from models import Book, User


class TestCLIEdgeCases(unittest.TestCase):
    def test_select_book_from_matches_handles_invalid_and_cancel(self) -> None:
        b1 = Book("1984", "George Orwell", 1949)
        b2 = Book("1984", "George Orwell", 2003)

        buf = io.StringIO()
        with patch("builtins.input", side_effect=["abc", "99", "0"]), redirect_stdout(buf):
            selected = main.select_book_from_matches([b1, b2])
        self.assertIsNone(selected)
        self.assertIn("Invalid selection.", buf.getvalue())

    def test_prompt_int_rejects_non_digits(self) -> None:
        buf = io.StringIO()
        with patch("builtins.input", return_value="abc"), redirect_stdout(buf):
            self.assertIsNone(main.prompt_int("Year: "))

    def test_authenticate_user_rejects_empty_registration_then_exits(self) -> None:
        lib = Library("Test")
        lib.add_user(User("ali", password="1234"))
        buf = io.StringIO()
        with patch("builtins.input", side_effect=["2", "", "1234", "0"]), redirect_stdout(buf):
            user = main.authenticate_user(lib)
        self.assertIsNone(user)


if __name__ == "__main__":
    unittest.main()
