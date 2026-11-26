#!/usr/bin/env python3
"""
Task 2 - Data Processing and Visualization

Fetches students' test scores from a REST API (JSON), calculates the average
score and draws a bar chart (saved as PNG).

Expected JSON: a list of objects, e.g.
    [{"name": "Asha", "score": 88}, {"name": "Ravi", "score": 72}, ...]
(or an object that wraps that list under a key such as "data" / "students").

Usage:
    python task2_scores_chart.py --url https://your-api.example.com/students
    python task2_scores_chart.py --url <url> --name-key student --score-key marks
    python task2_scores_chart.py --demo        # offline sample data, no API needed
"""
import argparse
import statistics
import sys

import matplotlib

matplotlib.use("Agg")  # headless backend: works without a display
import matplotlib.pyplot as plt
import requests

DEMO_DATA = [
    {"name": "Asha", "score": 88},
    {"name": "Ravi", "score": 72},
    {"name": "Meera", "score": 95},
    {"name": "Kabir", "score": 64},
    {"name": "Sana", "score": 81},
    {"name": "Arjun", "score": 90},
]


def fetch_scores(url: str, timeout: int = 10):
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    # Accept either a bare list or a dict that wraps the list.
    if isinstance(payload, dict):
        for key in ("data", "students", "results", "items"):
            if isinstance(payload.get(key), list):
                return payload[key]
        raise ValueError("JSON object does not contain a list of students")
    return payload


def clean_records(records, name_key: str, score_key: str):
    """Keep only records with a name and a numeric score in the range 0-100."""
    cleaned = []
    for rec in records:
        try:
            name = str(rec[name_key]).strip()
            score = float(rec[score_key])
        except (KeyError, TypeError, ValueError):
            continue  # skip malformed rows
        if name and 0 <= score <= 100:
            cleaned.append((name, score))
    return cleaned


def plot_scores(records, average: float, out_file: str) -> None:
    names = [n for n, _ in records]
    scores = [s for _, s in records]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, scores, color="#4C78A8")
    ax.axhline(average, color="#E45756", linestyle="--", label=f"Average = {average:.2f}")

    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 1, f"{score:g}",
                ha="center", va="bottom", fontsize=9)

    ax.set_title("Students' Test Scores")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 110)
    ax.legend()
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    fig.savefig(out_file, dpi=150)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="Average + bar chart of student scores.")
    parser.add_argument("--url", help="API endpoint returning student scores as JSON")
    parser.add_argument("--demo", action="store_true", help="use built-in sample data")
    parser.add_argument("--name-key", default="name", help="JSON field for student name")
    parser.add_argument("--score-key", default="score", help="JSON field for the score")
    parser.add_argument("--out", default="scores_chart.png", help="output image file")
    args = parser.parse_args()

    if not args.url and not args.demo:
        parser.error("provide --url <api> or use --demo")

    try:
        raw = DEMO_DATA if args.demo else fetch_scores(args.url)
    except (requests.RequestException, ValueError) as exc:
        print(f"Could not fetch data: {exc}", file=sys.stderr)
        return 1

    records = clean_records(raw, args.name_key, args.score_key)
    if not records:
        print("No valid records found.", file=sys.stderr)
        return 1

    average = statistics.mean(score for _, score in records)

    print(f"{'Student':<15} {'Score':>6}")
    print("-" * 22)
    for name, score in records:
        print(f"{name:<15} {score:>6.1f}")
    print("-" * 22)
    print(f"{'Average':<15} {average:>6.2f}")
    print(f"Highest: {max(records, key=lambda r: r[1])[0]} | "
          f"Lowest: {min(records, key=lambda r: r[1])[0]}")

    plot_scores(records, average, args.out)
    print(f"\nBar chart saved to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())