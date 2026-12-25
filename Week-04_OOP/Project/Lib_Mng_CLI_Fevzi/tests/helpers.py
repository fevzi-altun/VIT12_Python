"""Ortak test yardimcilari ve fabrika fonksiyonlari."""

from library import Library
from models.book import Book, Magazine, Novel
from models.user import User


def build_populated_library(name: str = "TEAM-3 Library") -> Library:
    """Farkli kitap turleri, ayni isimli kopyalar ve kullanicilarla Library uretir."""
    lib = Library(name=name)
    lib.add_book(Novel("1984", "George Orwell", 1949, genre="Dystopian"))
    lib.add_book(Book("1984", "George Orwell", 2003))
    lib.add_book(Novel("Suç ve Ceza", "Fyodor Dostoyevski", 1866, genre="Classic"))
    lib.add_book(Magazine("Bilim ve Teknik", "TÜBİTAK", 2025, issue="688"))
    lib.add_user(User("ali", password="1234"))
    lib.add_user(User("ayse", password="5678"))
    return lib
