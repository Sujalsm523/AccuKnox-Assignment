#!/usr/bin/env python3
"""
Task 3 - CSV Data Import to a Database

Reads user records (name, email) from a CSV file, validates them and inserts
them into a SQLite database.

Usage:
    python task3_csv_import.py users.csv
    python task3_csv_import.py users.csv --db users.db
"""
import argparse
import csv
import re
import sqlite3
import sys

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
        """
    )
    conn.commit()


def import_csv(csv_path: str, conn: sqlite3.Connection) -> dict:
    stats = {"inserted": 0, "duplicates": 0, "invalid": 0}

    # newline="" is what the csv module expects; utf-8-sig strips an Excel BOM.
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"name", "email"}
        if not reader.fieldnames or not required.issubset(
            {h.strip().lower() for h in reader.fieldnames}
        ):
            raise ValueError("CSV must contain 'name' and 'email' columns")

        for line_no, row in enumerate(reader, start=2):  # line 1 is the header
            row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            name, email = row.get("name", ""), row.get("email", "").lower()

            if not name or not EMAIL_RE.match(email):
                print(f"  line {line_no}: skipped invalid row -> {row}")
                stats["invalid"] += 1
                continue

            # Parameterised query: user data can never be executed as SQL.
            cur = conn.execute(
                "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email)
            )
            if cur.rowcount:
                stats["inserted"] += 1
            else:
                stats["duplicates"] += 1

    conn.commit()  # one commit for the whole file = fast and atomic
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Import users from CSV into SQLite.")
    parser.add_argument("csv_file", help="path to the CSV file")
    parser.add_argument("--db", default="users.db", help="SQLite file path")
    args = parser.parse_args()

    try:
        with sqlite3.connect(args.db) as conn:
            init_db(conn)
            stats = import_csv(args.csv_file, conn)
            total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    except FileNotFoundError:
        print(f"File not found: {args.csv_file}", file=sys.stderr)
        return 1
    except (ValueError, csv.Error, sqlite3.Error) as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        return 1

    print(f"\nInserted: {stats['inserted']} | Duplicates skipped: {stats['duplicates']} "
          f"| Invalid skipped: {stats['invalid']}")
    print(f"\n{'ID':<4} {'Name':<20} {'Email'}")
    print("-" * 50)
    for uid, name, email in rows:
        print(f"{uid:<4} {name:<20} {email}")
    print(f"\nTotal users in database: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())