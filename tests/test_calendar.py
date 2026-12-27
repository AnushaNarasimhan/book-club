"""Tests for the 2027 calendar, the generated site and the thread builder.

Run with: pytest -q
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_site  # noqa: E402
import open_week  # noqa: E402
import validate_schedule  # noqa: E402

DATA = build_site.load(ROOT / "schedule" / "2027.yaml")


def test_schedule_shape():
    assert len(DATA["stories"]) == 52
    assert len(DATA["books"]) == 12
    assert {s["access"] for s in DATA["stories"]} == {"free"}
    assert all(s.get("country") for s in DATA["stories"])
    assert all(s.get("link") for s in DATA["stories"])


def test_validator_accepts_the_real_schedule():
    assert validate_schedule.main([]) == 0


def test_validator_rejects_a_duplicate_story(tmp_path):
    broken = {"year": 2027, "club": DATA["club"], "tiers": DATA["tiers"],
              "quarters": DATA["quarters"], "books": DATA["books"],
              "stories": DATA["stories"] + [DATA["stories"][0]]}
    path = tmp_path / "broken.yaml"
    path.write_text(build_site.yaml.safe_dump(broken, allow_unicode=True), encoding="utf-8")
    assert validate_schedule.main(["validate", str(path)]) == 1


@pytest.mark.parametrize(
    "year,month,expected",
    [(2027, 1, 31), (2027, 2, 28), (2027, 12, 26), (2028, 2, 27)],
)
def test_last_sunday(year, month, expected):
    assert validate_schedule.last_sunday(year, month) == dt.date(year, month, expected)


def test_draft_on_a_story_sunday():
    items = open_week.due(DATA, dt.date(2027, 1, 3))
    assert [i["kind"] for i in items] == ["story"]
    assert items[0]["title"] == "Kew Gardens"


def test_draft_when_the_book_opens():
    items = open_week.due(DATA, dt.date(2027, 1, 24))
    kinds = sorted(i["kind"] for i in items)
    assert kinds == ["book", "story"]  # the last week starts on a story Sunday
    book = next(i for i in items if i["kind"] == "book")
    assert book["title"] == "The Design of Everyday Things"


def test_nothing_due_on_an_off_day():
    assert open_week.due(DATA, dt.date(2026, 12, 27)) == []


def test_book_draft_hides_spoilers_and_mentions_no_meeting():
    book = next(i for i in DATA["books"] if i["title"] == "The Design of Everyday Things")
    book = dict(book, kind="book")
    title, body = open_week.book_thread(DATA, book)
    assert title == "Book club · 31 January · The Design of Everyday Things"
    assert "<details>" in body
    assert "no call" in body.lower()  # says so explicitly, and has no time or join link
    assert "join:" not in body.lower()
    assert "19:00" not in body


def test_ics_is_2028_safe_and_well_formed():
    ics = build_site.build_ics(build_site.items_of(DATA), DATA)
    assert "PRODID:-//Short Story Sundays//2027//EN" in ics
    assert ics.count("BEGIN:VEVENT") == 64
    assert ics.endswith("\r\n")
    assert "SUMMARY:Book: The Design of Everyday Things" in ics
    # No live meetings: 64 all-day events, none timed.
    assert ics.count("DTSTART;VALUE=DATE:") == 64
    assert "T133000Z" not in ics
    for line in ics.split("\r\n"):
        assert len(line.encode("utf-8")) <= 75, line


def test_ics_folds_long_descriptions():
    folded = build_site.ics_fold("DESCRIPTION:" + "a" * 200)
    parts = folded.split("\r\n ")
    assert len(parts) > 1
    assert all(len(p.encode("utf-8")) <= 75 for p in parts)


def test_site_renders_every_selection():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    assert page.count('class="week') == 64
    assert page.count("tag free") == 52
    assert "Kew Gardens" in page
    assert "goodreads.com" in page
