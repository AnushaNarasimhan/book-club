#!/usr/bin/env python3
"""Check schedule/<year>.yaml before it ever reaches the site.

The rules are the ones the club agreed to: Sundays only, the last Sunday of
each month is a book, no double-booking, and every story has a link a reader
can actually open.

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
    day = dt.date(year, month + 1, 1) - dt.timedelta(days=1) if month < 12 else dt.date(year, 12, 31)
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
    for kind, items in (("story", stories), ("book", books)):
        for item in items:
            date = as_date(item["date"])
            title = item.get("title", "<untitled>")
            label = f"{date} {title}"

            if date.year != year:
                problems.append(f"{label}: outside {year} ({date.year})")
            if date.weekday() != 6:
                problems.append(f"{label}: {date:%A}, not a Sunday")
            if date in seen:
                problems.append(f"{label}: {date} already used by {seen[date]}")
            else:
                seen[date] = title
            if item.get("quarter") not in quarters:
                problems.append(f"{label}: unknown quarter {item.get('quarter')!r}")
            if kind == "story":
                link = str(item.get("link", ""))
                if not link.startswith("https://"):
                    problems.append(f"{label}: link must be https, got {link!r}")
                if not item.get("source"):
                    problems.append(f"{label}: missing source")
            else:
                if date != last_sunday(date.year, date.month):
                    problems.append(f"{label}: book week should be the last Sunday of the month")

    for month in range(1, 13):
        date = last_sunday(year, month)
        if date not in seen:
            problems.append(f"{date}: no book discussion scheduled for {date:%B}")

    if problems:
        print(f"{path}: {len(problems)} problem(s)")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print(f"{path}: ok — {len(stories)} stories, {len(books)} books, {len(seen)} dates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
