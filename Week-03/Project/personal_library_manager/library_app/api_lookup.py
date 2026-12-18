"""Bonus module: look up book details from the Open Library API."""

import requests

OPEN_LIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"


def lookup_book(title, timeout=5):
    """Fetch book metadata for a given title from Open Library.

    Returns a dict with 'title', 'author', 'year' (int or None), and 'genre',
    or None if no match is found or a network/parsing error occurs.
    """
    cleaned_title = (title or "").strip()
    if not cleaned_title:
        return None

    try:
        response = requests.get(
            OPEN_LIBRARY_SEARCH_URL,
            params={"title": cleaned_title, "limit": 5},
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.exceptions.RequestException as exc:
        print(f"Network lookup failed ({exc}). Falling back to manual entry.")
        return None
    except ValueError:
        print("Could not read API response. Falling back to manual entry.")
        return None

    if not isinstance(payload, dict):
        return None

    docs = payload.get("docs") or []
    if not docs:
        print(
            f"No online match found for '{cleaned_title}'. Please enter details manually."
        )
        return None

    top_doc = docs[0]
 
    if not isinstance(top_doc, dict):
        return None

    found_title = str(top_doc.get("title") or "").strip()

    authors = top_doc.get("author_name") or []
    author = str(authors[0]).strip() if authors else ""

    raw_year = top_doc.get("first_publish_year")
    year = (
        raw_year
        if isinstance(raw_year, int) and not isinstance(raw_year, bool) and raw_year >= 0
        else None
    )

    subjects = top_doc.get("subject") or []

    genre = str(subjects[0]).strip() if subjects else ""

    if not found_title and not author and year is None and not genre:
        return None

    return {
        "title": found_title,
        "author": author,
        "year": year,
        "genre": genre,
    }