#!/usr/bin/env python3
"""Work out which discussion threads are due today, and write them.

A story thread is due on its Sunday. A book thread opens a few days before the
discussion (see club.book_thread_opens_before_days), so the week has room to
talk before the call.

    python scripts/open_week.py --date 2027-01-03      # one story thread
    python scripts/open_week.py --date 2027-01-28      # the January book thread
    python scripts/open_week.py --date 2026-12-29      # nothing due

Writes .week/threads/<date>-<kind>.md and .title, and sets `count` on
--github-output. Used by .github/workflows/weekly.yml.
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
THREAD_DIR = ROOT / ".week" / "threads"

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
            "Spoilers are fine in this thread — it is the week's story.",
            f"House rules: [docs/club-rules.md](../blob/main/docs/club-rules.md). Reviews: {club['blog']}",
        ]
    )
    return title, body + "\n"


def pace_lines(date: dt.date) -> list[str]:
    """Four-Sunday pacing, so nobody has to count chapters in their edition."""
    lines = []
    for days, pct in ((21, 25), (14, 50), (7, 75)):
        lines.append(f"- {pct}% by {(date - dt.timedelta(days=days)):%-d %B}")
    lines.append(f"- 100% by {date:%-d %B}, discussion that evening")
    return lines


def book_thread(data: dict, item: dict) -> tuple[str, str]:
    club = data["club"]
    quarter = quarter_of(data, item.get("quarter", ""))
    date = as_date(item["date"])
    title = f"Book club · {date:%-d %B} · {item['title']}"
    body = "\n".join(
        [
            f"**{item['title']}** — {item['author']}",
            "",
            f"*{item.get('note', '')}*",
            "",
            f"Discussion: {date:%A %-d %B}, {club['book_discussion_time']} "
            f"{club.get('timezone_label', '')}, live and in this thread.",
            *([f"Join: {club['meeting_url']}"] if club.get("meeting_url") else []),
            "",
            "This thread opens early on purpose — post as you read, chapter by chapter.",
            "",
            "**Pace** — four Sundays, whatever your edition's page count:",
            "",
            *pace_lines(date),
            "",
            "**Bring**",
            "",
            *[f"- {q}" for q in BOOK_QUESTIONS],
            "",
            "---",
            f"*{quarter['name']}* — {quarter['blurb']}",
            "Spoilers: mark anything past the halfway point with a `> spoiler` block until discussion day.",
            f"House rules: [docs/club-rules.md](../blob/main/docs/club-rules.md). Reviews: {club['blog']}",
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
    lead = int(data["club"].get("book_thread_opens_before_days", 3))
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
    parser.add_argument("--github-output", help="path to GITHUB_OUTPUT")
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
        THREAD_DIR.mkdir(parents=True, exist_ok=True)
        stem = f"{day:%Y%m%d}-{item['kind']}"
        (THREAD_DIR / f"{stem}.md").write_text(body, encoding="utf-8")
        (THREAD_DIR / f"{stem}.title").write_text(title + "\n", encoding="utf-8")

    if args.github_output:
        with Path(args.github_output).open("a", encoding="utf-8") as fh:
            fh.write(f"count={len(items)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
