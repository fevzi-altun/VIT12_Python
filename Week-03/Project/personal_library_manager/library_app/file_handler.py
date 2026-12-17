"""Handles reading and writing JSON and CSV library files."""

import csv
import json
import os

CSV_FIELDNAMES = ["title", "author", "year", "genre"]


def load_library(filepath):
    """Load the list of books from a JSON file."""
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
            print("Warning: Library file format was invalid. Starting with an empty library.")
            return []
    except json.JSONDecodeError:
        print(f"Warning: Could not parse '{filepath}' (corrupted JSON). Starting with an empty library.")
        return []
    except OSError as exc:
        print(f"Warning: Could not read '{filepath}': {exc}. Starting with an empty library.")
        return []


def save_library(filepath, books):
    """Save the list of books to a JSON file with readable formatting."""
    parent_dir = os.path.dirname(filepath)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    try:
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(books, file, indent=4, ensure_ascii=False)
    except OSError as exc:
        print(f"Error: Failed to save library to '{filepath}': {exc}")


def export_to_csv(books, filepath):
    """Export the list of books to a CSV file with headers."""
    parent_dir = os.path.dirname(filepath)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            for book in books:
                writer.writerow(
                    {
                        "title": book.get("title", ""),
                        "author": book.get("author", ""),
                        "year": book.get("year", ""),
                        "genre": book.get("genre", ""),
                    }
                )
        return True
    except OSError as exc:
        print(f"Error: Failed to export CSV to '{filepath}': {exc}")
        return False


def import_from_csv(filepath):
    """Import books from a CSV file and return a list of book dicts."""
    imported_books = []
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row_number, row in enumerate(reader, start=2):
                title = (row.get("title") or "").strip()
                author = (row.get("author") or "").strip()
                genre = (row.get("genre") or "").strip()
                raw_year = (row.get("year") or "").strip()

                if not title or not author:
                    print(f"Skipping row {row_number}: missing title or author.")
                    continue

                try:
                    year = int(raw_year)
                except ValueError:
                    print(f"Skipping row {row_number}: invalid year '{raw_year}'.")
                    continue

                imported_books.append(
                    {
                        "title": title,
                        "author": author,
                        "year": year,
                        "genre": genre or "Unknown",
                    }
                )
        return imported_books
    except FileNotFoundError:
        print(f"Error: CSV file '{filepath}' was not found.")
        return []
    except OSError as exc:
        print(f"Error: Could not read CSV file '{filepath}': {exc}")
        return []