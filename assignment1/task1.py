#!/usr/bin/env python3
"""
Task 1 - API Data Retrieval and Storage

Fetches a list of books (title, author, publication year) from a public REST
API (Open Library), stores them in a local SQLite database and prints them.

Usage:
    python task1_books_api.py                       # default search: "python"
    python task1_books_api.py --query "machine learning" --limit 15
    python task1_books_api.py --url http://localhost:8000/search.json   # custom API
"""
import argparse
import sqlite3
import sys

import requests

DEFAULT_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"


def fetch_books(query: str, limit: int, url: str = DEFAULT_URL, timeout: int = 10):
    """Call the REST API and return a list of (title, author, year) tuples."""
    params = {
        "q": query,
        "limit": limit,
        "fields": "title,author_name,first_publish_year",
    }
    # A timeout is important: never let an external service hang your program.
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()  # raises on 4xx / 5xx

    docs = response.json().get("docs", [])
    books = []
    for doc in docs:
        title = (doc.get("title") or "").strip()
        if not title:
            continue  # skip malformed records instead of crashing
        authors = doc.get("author_name") or ["Unknown"]
        year = doc.get("first_publish_year")
        books.append((
            title,
            ", ".join(authors[:3]),  # keep at most 3 authors for readability
            year if isinstance(year, int) else None,
        ))
    return books


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            title            TEXT NOT NULL,
            author           TEXT NOT NULL,
            publication_year INTEGER,
            UNIQUE (title, author)          -- re-running the script won't duplicate rows
        )
        """
    )
    conn.commit()


def save_books(conn: sqlite3.Connection, books) -> int:
    """Insert books using a parameterised query (prevents SQL injection)."""
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
        books,
    )
    conn.commit()
    return conn.total_changes - before


def display_books(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        "SELECT id, title, author, publication_year FROM books ORDER BY id"
    ).fetchall()
    if not rows:
        print("No books in the database.")
        return

    print(f"\n{'ID':<4} {'Title':<45} {'Author':<30} {'Year':<6}")
    print("-" * 88)
    for book_id, title, author, year in rows:
        print(f"{book_id:<4} {title[:44]:<45} {author[:29]:<30} {year if year else 'N/A':<6}")
    print(f"\nTotal books stored: {len(rows)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch books from an API into SQLite.")
    parser.add_argument("--query", default="python", help="search term (default: python)")
    parser.add_argument("--limit", type=int, default=20, help="number of books to fetch")
    parser.add_argument("--url", default=DEFAULT_URL, help="API endpoint")
    parser.add_argument("--db", default=DB_PATH, help="SQLite file path")
    args = parser.parse_args()

    try:
        books = fetch_books(args.query, args.limit, args.url)
    except requests.RequestException as exc:
        print(f"API request failed: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:  # invalid JSON
        print(f"API returned invalid JSON: {exc}", file=sys.stderr)
        return 1

    print(f"Fetched {len(books)} books from the API.")

    with sqlite3.connect(args.db) as conn:
        init_db(conn)
        inserted = save_books(conn, books)
        print(f"Inserted {inserted} new rows ({len(books) - inserted} duplicates skipped).")
        display_books(conn)
    return 0


if __name__ == "__main__":
    sys.exit(main())