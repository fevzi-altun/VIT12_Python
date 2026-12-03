# Library dictionary:
# library = {
#     "Python101": "Available",
#     "DataScience": "Available",
#     "Algorithms": "Available"
# }
# Menu options:

# 1 - Add Book
# 2 - Borrow Book
# 3 - Return Book
# 4 - View All Books
# 5 - Exit
# Features:

# Add new book (Available)
# Borrow → Borrowed
# Return → Available
# Show all books + statistics
# Exit
# 👉 Extra:

# Make book names case-insensitive (lower()).
# Track borrowed books in a set.
# Prevent adding duplicate books
library = {
    "Python101": "Available",
     "DataScience": "Available",
     "Algorithms": "Available"
}
def show_books(catalog: dict[str, str]) -> None:
  print("\n--- Library Catalog ---")
  for title, status in catalog.items():
    print(f"- {title}: {status}")


def borrow_book(catalog: dict[str, str], title: str) -> None:
  title = title.strip().lower()

  for key in catalog:
    if key.lower() == title:
      if catalog[key] == "Available":
        catalog[key] = "Checked Out"
        print(f"You borrowed '{key}'.")
      else:
        print(f"'{key}' is currently {catalog[key]}.")
      return

  print(f"'{title}' does not exist in the library.")
  if title.lower() not in catalog:
    print(f"'{title}' does not exist in the library.")
  elif catalog[title] != "Available":
    print(f"'{title}' is currently {catalog[title]}.")
  else:
    catalog[title] = "Checked Out"
    print(f"You borrowed '{title}'.")


def return_book(catalog: dict[str, str], title: str) -> None:
  if title not in catalog:
    print(f"'{title}' does not belong to this library.")
  elif catalog[title] == "Available":
    print(f"'{title}' is already Available.")
  else:
    catalog[title] = "Available"
    print(f"You returned '{title}'.")


def add_book(
    catalog: dict[str, str], title: str, status: str = "Available"
) -> None:
  if title in catalog:
    print(f"'{title}' is already in the catalog.")
  else:
    catalog[title] = status
    print(f"Added '{title}' ({status}).")



print("Show books:")
show_books(library)

print("\nBorrow the book 'python101'\n")
borrow_book(library, "python101")

print("\nBorrow the book 'python101'\n")
borrow_book(library, "python101")  # Already checked out

print("\nReturn the book 'python101'\n")
return_book(library, "python101")

print("\nAdd book'LinearAlgebra'\n")
add_book(library, "LinearAlgebra")
show_books(library)