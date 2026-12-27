#!/usr/bin/env python3
"""Check schedule/<year>.yaml before it ever reaches the site.

The rules the club agreed to: a story every Sunday, a book discussed on the
last Sunday of each month, no duplicate stories, and every free read has a
link a reader can actually open.

Usage: python scripts/validate_schedule.py [schedule/2027.yaml]
Exit code 0 when valid, 1 with a list of problems otherwise.
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEDULE = ROOT / "schedule" / "2027.yaml"


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def as_date(value) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def last_sunday(year: int, month: int) -> dt.date:
    if month == 12:
        day = dt.date(year, 12, 31)
    else:
        day = dt.date(year, month + 1, 1) - dt.timedelta(days=1)
    return day - dt.timedelta(days=(day.weekday() + 1) % 7)


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_SCHEDULE
    data = load(path)
    problems: list[str] = []

    year = int(data["year"])
    stories = data.get("stories") or []
    books = data.get("books") or []
    quarters = {q["id"] for q in data.get("quarters", [])}
    tiers = {t["id"]: t["target"] for t in data.get("tiers", [])}

    if len(stories) != tiers.get("stories", len(stories)):
        problems.append(f"expected {tiers.get('stories')} stories, found {len(stories)}")
    if len(books) != tiers.get("books", len(books)):
        problems.append(f"expected {tiers.get('books')} books, found {len(books)}")

    seen: dict[dt.date, str] = {}
    free = library = 0

    for item in stories:
        date = as_date(item["date"])
        label = f"{date} {item.get('title', '<untitled>')}"
        if date.year != year:
            problems.append(f"{label}: outside {year}")
        if date.weekday() != 6:
            problems.append(f"{label}: {date:%A}, not a Sunday")
        if date in seen:
            problems.append(f"{label}: {date} already has {seen[date]}")
        else:
            seen[date] = item.get("title", "")

        access = item.get("access")
        if access not in ("free", "library"):
            problems.append(f"{label}: access must be 'free' or 'library', got {access!r}")
        elif access == "free":
            free += 1
            if not str(item.get("link", "")).startswith("https://"):
                problems.append(f"{label}: free read needs an https link")
            if not item.get("source"):
                problems.append(f"{label}: free read needs a source")
        else:
            library += 1

        if item.get("quarter") not in quarters:
            problems.append(f"{label}: unknown quarter {item.get('quarter')!r}")
        if not item.get("country"):
            problems.append(f"{label}: missing country")
        discuss = item.get("discuss")
        if discuss and not str(discuss).startswith("https://"):
            problems.append(f"{label}: discuss link must be https, got {discuss!r}")
        post = item.get("post")
        if post and not str(post).startswith("https://"):
            problems.append(f"{label}: post link must be https, got {post!r}")

    for item in books:
        date = as_date(item["date"])
        label = f"{date} {item.get('title', '<untitled>')}"
        if date.year != year:
            problems.append(f"{label}: outside {year}")
        if date != last_sunday(date.year, date.month):
            problems.append(f"{label}: book discussion should be the last Sunday of the month")
        if item.get("quarter") not in quarters:
            problems.append(f"{label}: unknown quarter {item.get('quarter')!r}")

    for month in range(1, 13):
        date = last_sunday(year, month)
        if not any(as_date(b["date"]) == date for b in books):
            problems.append(f"{date}: no book discussion scheduled for {date:%B}")

    if problems:
        print(f"{path}: {len(problems)} problem(s)")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print(
        f"{path}: ok — {len(stories)} stories ({free} free, {library} library), "
        f"{len(books)} books"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
