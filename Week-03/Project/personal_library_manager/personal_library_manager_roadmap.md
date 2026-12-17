# Personal Library Manager — Development Roadmap

A console-based Python application organized as a proper package, using **JSON** for persistent storage, **CSV** for import/export, **`os`** for path checks, explicit **`try/except`** error handling, and an optional **Open Library API** lookup.

---

## 📁 Required Project Structure

```text
project_root/
├── library_app/
│   ├── __init__.py          # Marks library_app as a Python package
│   ├── file_handler.py      # JSON and CSV read/write functions
│   ├── book_operations.py   # Add, view, search, and delete logic
│   └── api_lookup.py        # (Bonus) Open Library API lookup
├── data/
│   └── library.json         # Created automatically on first run
└── main.py                  # Entry point (menu and main loop)
```

---

## 💾 Data Format

Each book is stored as a dictionary inside a list in `data/library.json`:

```json
[
    {
        "title": "Dune",
        "author": "Frank Herbert",
        "year": 1965,
        "genre": "Science Fiction"
    }
]
```

---

## 🗺️ Step-by-Step Implementation Plan

### Step 1: Project Setup
- [ ] Create the `library_app/` folder and add an empty `__init__.py` file.
- [ ] Create empty files: `library_app/file_handler.py`, `library_app/book_operations.py`, `library_app/api_lookup.py`, and `main.py`.
- [ ] Create the `data/` folder (or let `save_library()` create it automatically using `os.makedirs(..., exist_ok=True)`).

### Step 2: File & Data Persistence (`library_app/file_handler.py`)
- [ ] **`load_library(filepath)`**
  - Check if the file exists using `os.path.exists(filepath)`. If not, return `[]`.
  - Open and parse JSON with `json.load()`.
  - Catch `json.JSONDecodeError` (broken/corrupted JSON), print a friendly message, and return `[]`.
- [ ] **`save_library(filepath, books)`**
  - Ensure parent directory exists (`os.makedirs(os.path.dirname(filepath), exist_ok=True)`).
  - Write books to disk with `json.dump(books, file, indent=4)`.
- [ ] **`export_to_csv(books, filepath)`**
  - Use `csv.DictWriter` with fieldnames `["title", "author", "year", "genre"]`.
  - Write the header row and all book dictionaries.
- [ ] **`import_from_csv(filepath)`**
  - Use `csv.DictReader` to read rows and convert `year` to `int` safely.
  - Catch `FileNotFoundError` if the CSV file does not exist and return `[]`.

### Step 3: Core Book Operations (`library_app/book_operations.py`)
- [ ] **`add_book(books)`**
  - Prompt the user for `title`, `author`, `year`, and `genre`.
  - Validate `year` in a loop with `try ... except ValueError:` so non-numeric input asks again instead of crashing.
  - Append the new book dictionary to `books`.
- [ ] **`view_books(books)`**
  - If `books` is empty, print a clear message (e.g., `"Your library is empty."`).
  - Otherwise, print every book in a clean, aligned table format.
- [ ] **`search_books(books)`**
  - Prompt for a search term.
  - Match case-insensitively against both `title` and `author`.
- [ ] **`delete_book(books)`**
  - Prompt for a book title.
  - Remove the matching book if found; otherwise print a clear message without crashing.

### Step 4: Main Menu & Program Loop (`main.py`)
- [ ] **`main_menu()`**
  - Print the menu options (`1`–`7`) and return the user's choice.
- [ ] **`main()`**
  - Load `data/library.json` on startup via `load_library()`.
  - Call functions imported from `library_app`.
  - Immediately call `save_library("data/library.json", books)` after every change (**add**, **delete**, **import**).

### Step 5: Bonus — Online Book Lookup (`library_app/api_lookup.py`)
- [ ] Install `requests` if needed (`pip install requests`).
- [ ] **`lookup_book(title)`**
  - Call `requests.get("https://openlibrary.org/search.json", params={"title": title}, timeout=5)`.
  - Extract author and publication year from `data["docs"]`.
  - Catch `requests.exceptions.RequestException`, `ValueError`, `KeyError`, and `IndexError`.
  - On any error or no match, fall back cleanly to manual user input in `add_book()`.

---

## 🧪 Error Handling & Testing Checklist

Before submitting, test each of these scenarios:
- [ ] First run when `data/library.json` does not exist yet.
- [ ] Corrupted/invalid JSON inside `data/library.json`.
- [ ] Typing non-numeric input (e.g., `abc`) for `Year`.
- [ ] Importing from a CSV file path that does not exist.
- [ ] Deleting a book title that is not in the library.
- [ ] Verify at least 3 specific `except` blocks (e.g., `FileNotFoundError`, `ValueError`, `json.JSONDecodeError`) — no bare `except:`.
- [ ] Verify `data/library.json` updates immediately after every add, delete, or import.
- [ ] Verify CSV export and import both work correctly.