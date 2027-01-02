"""Tests for the 2027 calendar, the generated site and the thread builder.

Run with: pytest -q
"""

from __future__ import annotations

import copy
import datetime as dt
import json as jsonlib
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_site  # noqa: E402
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
    [(2027, 1, 31), (2027, 2, 28), (2027, 12, 31), (2028, 2, 29)],
)
def test_last_day(year, month, expected):
    assert validate_schedule.last_day(year, month) == dt.date(year, month, expected)


def test_ics_is_2028_safe_and_well_formed():
    ics = build_site.build_ics(build_site.items_of(DATA), DATA)
    assert f"PRODID:-//{DATA['club']['name']}//2027//EN" in ics
    assert ics.count("BEGIN:VEVENT") == 64
    assert ics.endswith("\r\n")
    assert ics.count("SUMMARY:Book: ") == 12
    assert f"SUMMARY:Book: {DATA['books'][0]['title']}" in ics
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
    assert "goodreads.com/search" not in page  # no book reading links


def test_review_link_appears_only_from_the_date():
    kew = next(s for s in DATA["stories"] if s["title"] == "Kew Gardens")
    before = build_site.week_html(dict(kew, kind="story"), dt.date(2026, 12, 27))
    assert "review</a>" not in before
    assert 'data-post="https://www.readwithanu.com/kew-gardens/"' in before
    on_the_day = build_site.week_html(dict(kew, kind="story"), dt.date(2027, 1, 3))
    assert "review</a>" in on_the_day


def test_post_and_thread_links_render():
    kew = next(s for s in DATA["stories"] if s["title"] == "Kew Gardens")
    item = dict(
        kew,
        kind="story",
        post="https://www.readwithanu.com/kew-gardens/",
        discuss="https://www.goodreads.com/topic/show/12345",
    )
    html = build_site.week_html(item, dt.date(2027, 1, 10))
    assert 'href="https://www.readwithanu.com/kew-gardens/"' in html
    assert "review</a>" in html
    assert "thread</a>" in html


def test_external_links_open_in_a_new_tab():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    external = [a for a in re.findall(r"<a [^>]*>", page) if 'href="http' in a]
    assert len(external) > 50
    for anchor in external:
        assert 'target="_blank"' in anchor, anchor
        assert 'rel="noopener"' in anchor, anchor


def test_dates_are_machine_readable():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    assert '<time datetime="2027-01-03">' in page
    assert '<time datetime="2027-01-31">' in page


def test_next_up_is_recomputed_in_the_browser():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    match = re.search(
        r'<script type="application/json" id="schedule-data">(.*?)</script>', page, re.S
    )
    assert match, "schedule payload missing"
    payload = jsonlib.loads(match.group(1))
    assert len(payload) == 64
    assert {"date", "title", "author", "kind", "link"} <= set(payload[0])
    dates = [p["date"] for p in payload]
    assert dates == [i["date"].isoformat() for i in build_site.items_of(DATA)]
    assert dates == sorted(dates)
    # every row is addressable by date and kind, so the script can move the highlight
    rows = re.findall(
        r'<div class="week[^>]*data-date="\d{4}-\d{2}-\d{2}"[^>]*data-kind="(story|book)"', page
    )
    assert len(rows) == 64
    assert rows.count("story") == 52
    assert rows.count("book") == 12
    # the server-rendered card stays as the no-JavaScript fallback
    assert 'id="next"' in page
    assert 'class="label"' in page
    assert "schedule-data" in page.split("</main>")[1]


def test_ics_carries_review_and_thread_links():
    data = copy.deepcopy(DATA)
    story = next(s for s in data["stories"] if s["title"] == "Kew Gardens")
    story["post"] = "https://www.readwithanu.com/kew-gardens/"
    story["discuss"] = "https://www.goodreads.com/topic/show/12345"
    ics = build_site.build_ics(build_site.items_of(data), data)
    flat = ics.replace("\r\n ", "")  # unfold long DESCRIPTION lines
    assert "URL:https://www.readwithanu.com/kew-gardens/" in flat
    assert "Review: https://www.readwithanu.com/kew-gardens/" in flat
    assert "Thread: https://www.goodreads.com/topic/show/12345" in flat
    assert "Story Link: https://www.gutenberg.org/files/29220/29220-h/29220-h.htm" in flat
    # each label starts on its own line inside the description
    assert "\\nReview:" in flat
    assert "\\nThread:" in flat
    assert "\\nStory Link:" in flat

    # an entry with no review at all falls back to its reading link
    bare = dict(story, kind="story", post=None, discuss=None)
    flat_bare = build_site.build_ics([bare], data).replace("\r\n ", "")
    assert "URL:https://www.gutenberg.org/files/29220/29220-h/29220-h.htm" in flat_bare


def test_books_have_no_reading_link():
    book = next(b for b in DATA["books"] if b["title"] == "Code")
    html = build_site.week_html(dict(book, kind="book"), dt.date(2027, 9, 1))
    assert "goodreads.com" not in html
    assert "open it" not in html
    assert "review</a>" in html            # review links stay


def test_stories_keep_their_link():
    story = next(s for s in DATA["stories"] if s["title"] == "Kew Gardens")
    html = build_site.week_html(dict(story, kind="story"), dt.date(2026, 12, 30))
    assert 'href="https://www.gutenberg.org/files/29220/29220-h/29220-h.htm"' in html


def test_site_links_to_the_house_rules():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    assert "House rules" in page
    assert "docs/club-rules.md" in page


def test_jump_bar_reaches_every_section():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    for anchor in ("#next", "#take-part", "#year", "#q1", "#q4", "#m-2027-01", "#m-2027-12"):
        assert f'href="{anchor}"' in page, anchor
    for target in ('id="next"', 'id="take-part"', 'id="year"', 'id="q1"',
                   'id="q4"', 'id="m-2027-01"', 'id="m-2027-12"'):
        assert target in page, target


def test_blog_link_sits_above_the_fold():
    page = build_site.render(DATA, build_site.items_of(DATA), dt.date(2026, 12, 27))
    head = page.split('class="lede"')[0]
    assert "readwithanu.com" in head
    assert "Read With Anu" in head


def test_every_entry_has_a_review_url():
    for item in DATA["stories"] + DATA["books"]:
        assert item.get("post", "").startswith("https://www.readwithanu.com/")


def test_links_are_optional():
    kew = next(s for s in DATA["stories"] if s["title"] == "Kew Gardens")
    html = build_site.week_html(dict(kew, kind="story", post=None, discuss=None), dt.date(2026, 12, 27))
    assert "review</a>" not in html
    assert "thread</a>" not in html
