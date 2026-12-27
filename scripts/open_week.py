#!/usr/bin/env python3
"""Print (or write) the discussion thread for a given Sunday.

Used by .github/workflows/weekly.yml, which opens one GitHub issue per week.
Run it by hand to preview a thread:

    python scripts/open_week.py --date 2027-01-03
    python scripts/open_week.py --date 2026-12-27   # not a club week: skips

Writes .week/title.txt and .week/body.md, and sets these step outputs when
--github-output is given: skip, title, kind.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import zoneinfo
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEDULE = ROOT / "schedule" / "2027.yaml"
WEEK_DIR = ROOT / ".week"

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


def find(data: dict, day: dt.date) -> dict | None:
    for kind in ("stories", "books"):
        for raw in data.get(kind) or []:
            if as_date(raw["date"]) == day:
                item = dict(raw)
                item["kind"] = "story" if kind == "stories" else "book"
                return item
    return None


def quarter_of(data: dict, qid: str) -> dict:
    return next((q for q in data["quarters"] if q["id"] == qid), {"name": "", "blurb": ""})


def next_item(data: dict, day: dt.date) -> dict | None:
    later = []
    for kind in ("stories", "books"):
        for raw in data.get(kind) or []:
            item = dict(raw)
            item["date"] = as_date(item["date"])
            item["kind"] = "story" if kind == "stories" else "book"
            if item["date"] > day:
                later.append(item)
    return min(later, key=lambda i: i["date"]) if later else None


def body_for(data: dict, item: dict, day: dt.date) -> str:
    club = data["club"]
    quarter = quarter_of(data, item.get("quarter", ""))
    upcoming = next_item(data, day)
    link = item.get("link") or club["blog"]

    if item["kind"] == "story":
        lines = [
            f"**[{item['title']}]({link})** — {item['author']}"
            + (f", {item['published']}" if item.get("published") else ""),
            "",
            f"*{item.get('note', '')}*",
            "",
            f"Free to read at {item.get('source', 'the source')}. Twenty to thirty minutes, "
            "which is the point of doing this on a Sunday.",
            "",
            "**Some things to think about**",
            "",
        ]
        lines += [f"- {q}" for q in STORY_QUESTIONS]
        spoiler = "Spoilers are fine in this thread — it is the week's story."
    else:
        lines = [
            f"**{item['title']}** — {item['author']}",
            "",
            f"*{item.get('note', '')}*",
            "",
            f"Discussion at {club['book_discussion_time']} {club.get('timezone_label', club['timezone'])}, in this thread "
            "and on the monthly call if you can make it.",
            "",
            "**Bring**",
            "",
        ]
        lines += [f"- {q}" for q in BOOK_QUESTIONS]
        spoiler = (
            "Spoilers are open here, but mark anything past the halfway point with a "
            "`> spoiler` block so late readers can scroll past."
        )

    lines += [
        "",
        "---",
        f"*{quarter['name']}* — {quarter['blurb']}",
        spoiler,
        f"House rules: [docs/club-rules.md](../blob/main/docs/club-rules.md). "
        f"Reviews: {club['blog']}",
    ]
    if upcoming:
        kind = "story" if upcoming["kind"] == "story" else "book"
        lines.append(
            f"Next week: *{upcoming['title']}* ({kind}), {upcoming['date']:%A %-d %B}."
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD; defaults to today in the club timezone")
    parser.add_argument("--schedule", default=str(DEFAULT_SCHEDULE))
    parser.add_argument("--github-output", help="path to GITHUB_OUTPUT")
    args = parser.parse_args()

    data = load(Path(args.schedule))
    tz = zoneinfo.ZoneInfo(data["club"]["timezone"])
    day = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(tz).date()

    outputs: dict[str, str] = {"skip": "true"}
    item = find(data, day)
    if item:
        title = (
            f"Short Story Sundays · {day:%-d %B} · {item['title']}"
            if item["kind"] == "story"
            else f"Book club · {day:%-d %B} · {item['title']}"
        )
        WEEK_DIR.mkdir(exist_ok=True)
        (WEEK_DIR / "title.txt").write_text(title + "\n", encoding="utf-8")
        (WEEK_DIR / "body.md").write_text(body_for(data, item, day), encoding="utf-8")
        outputs = {"skip": "false", "title": title, "kind": item["kind"]}
        print(f"{day}: {title}")
    else:
        print(f"{day}: no club selection (book week is the last Sunday of the month)")

    if args.github_output:
        with Path(args.github_output).open("a", encoding="utf-8") as fh:
            for key, value in outputs.items():
                fh.write(f"{key}={value}\n")
    return 0


if __name__ == "__main__":
    os.environ.setdefault("PYTHONUTF8", "1")
    raise SystemExit(main())
