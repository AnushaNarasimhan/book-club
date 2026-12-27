#!/usr/bin/env python3
"""Draft this week's post and group topic from the schedule.

You write the review; this writes everything around it: the title, the author,
the free link, the note, three questions to open with, and the spoiler rule.
Paste the body into WordPress or the Goodreads topic and edit from there.

    python scripts/open_week.py --date 2027-01-03      # story Sunday
    python scripts/open_week.py --date 2027-01-24      # the week the book opens
    python scripts/open_week.py --date 2026-12-29      # nothing scheduled

Writes .week/drafts/<date>-<kind>.md and a matching .title file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import zoneinfo
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEDULE = ROOT / "schedule" / "2027.yaml"
DRAFT_DIR = ROOT / ".week" / "drafts"
RULES_URL = "https://github.com/AnushaNarasimhan/book-club/blob/main/docs/club-rules.md"

STORY_QUESTIONS = [
    "What did this story assume about the person reading it?",
    "Where did a system — a room, a rule, a machine — decide something a person should have decided?",
    "One line you would underline, and why that one.",
]

BOOK_QUESTIONS = [
    "One sentence: what did this change about how you see your own work?",
    "Which chapter would you hand to a colleague who says they do not read tech books?",
    "What did the author get wrong, or leave out?",
]


def as_date(value) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def quarter_of(data: dict, qid: str) -> dict:
    return next(
        (q for q in data["quarters"] if q["id"] == qid),
        {"name": "", "blurb": ""},
    )


def find_link(item: dict) -> str:
    if item.get("link"):
        return item["link"]
    query = item["title"].replace(" ", "+") + "+" + item["author"].replace(" ", "+")
    return f"https://www.goodreads.com/search?q={query}"


def story_thread(data: dict, item: dict) -> tuple[str, str]:
    club = data["club"]
    quarter = quarter_of(data, item.get("quarter", ""))
    title = f"Story Sunday · {as_date(item['date']):%-d %B} · {item['title']}"
    body = "\n".join(
        [
            f"**[{item['title']}]({find_link(item)})** — {item['author']}"
            + (f", {item['published']}" if item.get("published") else ""),
            "",
            f"*{item.get('note', '')}*",
            "",
            f"Reading time: twenty to thirty minutes. Access: {item.get('access', 'library')}"
            + (f" — {item.get('source')}" if item.get("source") else " — your library or ebook store"),
            "",
            "**Some things to think about**",
            "",
            *[f"- {q}" for q in STORY_QUESTIONS],
            "",
            "---",
            f"*{quarter['name']}* — {quarter['blurb']}",
            "Spoilers are fine here — it is the week's story.",
            f"House rules: {RULES_URL}. Reviews: {club['blog']}",
        ]
    )
    return title, body + "\n"


def book_thread(data: dict, item: dict) -> tuple[str, str]:
    club = data["club"]
    quarter = quarter_of(data, item.get("quarter", ""))
    date = as_date(item["date"])
    lead = int(club.get("book_thread_opens_before_days", 7))
    opens = date - dt.timedelta(days=lead)
    title = f"Book club · {date:%-d %B} · {item['title']}"
    body = "\n".join(
        [
            f"**{item['title']}** — {item['author']}",
            "",
            f"*{item.get('note', '')}*",
            "",
            f"The topic opens on {opens:%-d %B} and stays open through the end of the month — "
            "no call, no fixed time, no schedule but yours.",
            "",
            "Post as you read. A reaction after two chapters is as welcome as a verdict after the last page.",
            "",
            "**Bring**",
            "",
            *[f"- {q}" for q in BOOK_QUESTIONS],
            "",
            "---",
            f"*{quarter['name']}* — {quarter['blurb']}",
            "Spoilers: hide anything past the halfway point in a `<details><summary>spoiler</summary>` "
            "block until the last week of the month.",
            f"House rules: {RULES_URL}. Reviews: {club['blog']}",
        ]
    )
    return title, body + "\n"


def due(data: dict, day: dt.date) -> list[dict]:
    found = []
    for raw in data.get("stories") or []:
        if as_date(raw["date"]) == day:
            item = dict(raw)
            item["kind"] = "story"
            found.append(item)
    lead = int(data["club"].get("book_thread_opens_before_days", 7))
    for raw in data.get("books") or []:
        if as_date(raw["date"]) - dt.timedelta(days=lead) == day:
            item = dict(raw)
            item["kind"] = "book"
            found.append(item)
    return found


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD; defaults to today in the club timezone")
    parser.add_argument("--schedule", default=str(DEFAULT_SCHEDULE))
    parser.add_argument("--dry-run", action="store_true", help="print titles, write nothing")
    args = parser.parse_args()

    data = load(Path(args.schedule))
    tz = zoneinfo.ZoneInfo(data["club"]["timezone"])
    day = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(tz).date()

    items = due(data, day)
    if not items:
        print(f"{day}: nothing due")
    for item in items:
        title, body = (story_thread if item["kind"] == "story" else book_thread)(data, item)
        print(f"{day}: {title}")
        if args.dry_run:
            continue
        DRAFT_DIR.mkdir(parents=True, exist_ok=True)
        stem = f"{day:%Y%m%d}-{item['kind']}"
        (DRAFT_DIR / f"{stem}.md").write_text(body, encoding="utf-8")
        (DRAFT_DIR / f"{stem}.title").write_text(title + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
