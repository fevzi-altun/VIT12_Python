"""Handles reading and writing JSON and CSV library files."""

import csv
import json
import os


def load_library(filepath):
    """Load the list of books from a JSON file."""
    # TODO: Check with os.path.exists() and handle json.JSONDecodeError
    pass


def save_library(filepath, books):
    """Save the list of books to a JSON file with readable formatting."""
    # TODO: Ensure parent directory exists and dump JSON with indent=4
    pass


def export_to_csv(books, filepath):
    """Export the list of books to a CSV file with headers."""
    # TODO: Write header row (title, author, year, genre) and book rows
    pass


def import_from_csv(filepath):
    """Import books from a CSV file and return a list of book dicts."""
    # TODO: Handle FileNotFoundError and safely convert year to int
    pass
