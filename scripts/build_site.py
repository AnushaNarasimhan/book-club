#!/usr/bin/env python3
"""Render the club calendar to _site/index.html and _site/2027.ics.

Reads schedule/2027.yaml. No network, no dependencies beyond PyYAML.

Usage: python scripts/build_site.py [schedule/2027.yaml]
"""

from __future__ import annotations

import datetime as dt
import html
import json
import sys
import zoneinfo
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
DEFAULT_SCHEDULE = ROOT / "schedule" / "2027.yaml"
EXT = 'target="_blank" rel="noopener"'

CLIENT_JS = """
(function () {
  var holder = document.getElementById("schedule-data");
  var card = document.getElementById("next");
  if (!holder || !card) return;

  var items;
  try { items = JSON.parse(holder.textContent); } catch (e) { return; }
  if (!items.length) return;

  var ist = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" });
  var longDate = new Intl.DateTimeFormat("en-GB", {
    weekday: "long", day: "numeric", month: "long", timeZone: "UTC"
  });
  var today = ist.format(new Date());
  var startOfToday = Date.parse(today + "T00:00:00Z");
  var dayMs = 86400000;

  document.querySelectorAll(".week.today").forEach(function (row) {
    row.classList.remove("today");
  });

  var next = null;
  items.forEach(function (item) {
    if (item.date === today) {
      var rows = document.querySelectorAll(
        '.week[data-date="' + item.date + '"][data-kind="' + item.kind + '"]'
      );
      rows.forEach(function (row) { row.classList.add("today"); });
    }
    if (!next && item.date >= today) next = item;
  });

  if (!next) {
    card.innerHTML = '<p class="what">That is the whole year. 2028 is unwritten.</p>';
    return;
  }

  document.querySelectorAll(".week.next-up-row").forEach(function (row) {
    row.classList.remove("next-up-row");
  });
  var nextRow = document.querySelector(
    '.week[data-date="' + next.date + '"][data-kind="' + next.kind + '"]'
  );
  var days = Math.round((Date.parse(next.date + "T00:00:00Z") - startOfToday) / dayMs);
  if (nextRow && days > 0) nextRow.classList.add("next-up-row");

  // reveal review links only once the item's date has arrived
  document.querySelectorAll(".week[data-post]").forEach(function (row) {
    var when = row.getAttribute("data-date");
    var meta = row.querySelector(".meta");
    if (!meta) return;
    var existing = row.querySelector(".review-link");
    if (when <= today && !existing) {
      var review = document.createElement("a");
      review.className = "review-link";
      review.href = row.getAttribute("data-post");
      review.target = "_blank";
      review.rel = "noopener";
      review.textContent = "review";
      meta.appendChild(document.createTextNode(" \u00b7 "));
      meta.appendChild(review);
    } else if (when > today && existing) {
      existing.remove();
    }
  });

  var when = days === 0 ? "today" : (days === 1 ? "tomorrow" : "in " + days + " days");
  card.querySelector(".label").textContent =
    "Next up \u00b7 " + when + " \u00b7 " + (next.kind === "book" ? "book discussion" : "story");
  card.querySelector(".what").textContent = next.title;

  var line = card.querySelector(".when");
  line.textContent = "";
  var time = document.createElement("time");
  time.dateTime = next.date;
  time.textContent = longDate.format(new Date(next.date + "T12:00:00Z"));
  line.appendChild(time);
  line.appendChild(document.createTextNode(" \u00b7 " + next.author));
  if (next.link) {
    line.appendChild(document.createTextNode(" \u00b7 "));
    var link = document.createElement("a");
    link.href = next.link;
    link.target = "_blank";
    link.rel = "noopener";
    link.textContent = "open it";
    line.appendChild(link);
  }
})();
"""

CSS = """
:root {
  --bg: #fdfbf7; --fg: #23201c; --muted: #6e6558; --line: #e6dfd3;
  --card: #ffffff; --accent: #8a4b2f; --book: #2f5d50; --free: #3f6b3a;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #17150f; --fg: #ece6da; --muted: #a49a89; --line: #322d24;
    --card: #1f1c16; --accent: #d69369; --book: #7fb8a4; --free: #9cc78f;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0; padding: 3rem 1.5rem 5rem; background: var(--bg); color: var(--fg);
  font: 16px/1.6 ui-serif, Georgia, "Iowan Old Style", "Times New Roman", serif;
}
main { max-width: 44rem; margin: 0 auto; }
a { color: var(--accent); }
h1 { font-size: 2rem; line-height: 1.15; margin: 0 0 .4rem; letter-spacing: -.02em; }
h2 { font-size: 1.05rem; text-transform: uppercase; letter-spacing: .12em; color: var(--muted);
     margin: 3rem 0 .9rem; font-family: ui-sans-serif, system-ui, sans-serif; }
.kicker { font-family: ui-sans-serif, system-ui, sans-serif; font-size: .8rem;
          letter-spacing: .16em; text-transform: uppercase; color: var(--accent); margin: 0 0 1rem; }
.lede { color: var(--muted); margin: 0 0 1.2rem; }
.byline { font-family: ui-sans-serif, system-ui, sans-serif; font-size: .9rem;
          color: var(--muted); margin: -.15rem 0 1.05rem; }
.byline a { color: var(--accent); text-decoration: underline; text-underline-offset: .18em;
            text-decoration-thickness: 1px; }
.next { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 1.1rem 1.25rem; }
.next .label { font-family: ui-sans-serif, system-ui, sans-serif; font-size: .72rem;
               letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.next .when { font-size: .9rem; color: var(--muted); }
.next .what { font-size: 1.2rem; margin: .2rem 0 .1rem; }
.tiers { display: grid; gap: .6rem; grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr)); margin: 0; padding: 0; list-style: none; }
.tiers li { border: 1px solid var(--line); border-radius: 10px; padding: .7rem .8rem; background: var(--card); }
.tiers strong { display: block; font-size: .95rem; }
.tiers span { font-size: .8rem; color: var(--muted); }
html { scroll-behavior: smooth; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
.jump { position: sticky; top: 0; z-index: 5; display: flex; gap: .35rem; overflow-x: auto;
        margin: 0 0 1.1rem; padding: .55rem 0; background: var(--bg);
        border-bottom: 1px solid var(--line); scrollbar-width: none; }
.jump::-webkit-scrollbar { display: none; }
.jump a { font-family: ui-sans-serif, system-ui, sans-serif; font-size: .72rem;
          letter-spacing: .08em; text-transform: uppercase; color: var(--muted);
          text-decoration: none; white-space: nowrap; padding: .28rem .55rem;
          border: 1px solid var(--line); border-radius: 999px; }
.jump a:hover, .jump a:focus-visible { color: var(--fg); border-color: var(--muted); }
.quarter p.months { font-family: ui-sans-serif, system-ui, sans-serif; font-size: .74rem;
                    letter-spacing: .06em; text-transform: uppercase; margin: 0 0 .4rem; }
.quarter p.months a { color: var(--muted); text-decoration: none; }
.quarter p.months a:hover { color: var(--accent); }
section[id], h2[id], div[id], span[id] { scroll-margin-top: 3.6rem; }
@media (max-width: 30rem) {
  .jump { flex-wrap: wrap; overflow: visible; gap: .3rem; padding: .45rem 0; }
  .jump a { font-size: .66rem; padding: .22rem .45rem; }
  section[id], h2[id], div[id], span[id] { scroll-margin-top: 5.6rem; }
}
.quarter { margin: 2.4rem 0 0; }
.quarter h3 { font-size: 1.15rem; margin: 0 0 .15rem; }
.quarter p { margin: 0 0 .8rem; color: var(--muted); font-size: .92rem; }
.week { display: grid; grid-template-columns: 3.2rem 1fr; gap: .9rem; padding: .8rem 0; border-top: 1px solid var(--line); }
.week:first-of-type { border-top: 0; }
.week .date { font-family: ui-sans-serif, system-ui, sans-serif; text-align: center; color: var(--muted); }
.week .date time { display: block; }
.week .date b { display: block; font-size: 1.15rem; color: var(--fg); }
.week .date span { font-size: .68rem; text-transform: uppercase; letter-spacing: .1em; }
.week .title { font-size: 1.05rem; margin: 0; }
.week .meta { font-size: .82rem; color: var(--muted); margin: .1rem 0 .2rem; }
.week .note { font-size: .88rem; color: var(--muted); margin: 0; }
.week.book { background: var(--card); border-radius: 10px; padding: .8rem .9rem; border-top: 1px solid var(--line); }
.week.book .date b { color: var(--book); }
.tag { font-family: ui-sans-serif, system-ui, sans-serif; font-size: .66rem; letter-spacing: .1em;
       text-transform: uppercase; border: 1px solid currentColor; border-radius: 999px;
       padding: .05rem .45rem; margin-left: .35rem; vertical-align: .1em;
       display: inline-block; white-space: nowrap; }
.tag.book { color: var(--book); }
.tag.free { color: var(--free); }
.tag.library { color: var(--muted); }
.today { outline: 2px solid var(--accent); outline-offset: 2px; }
.week.next-up-row { box-shadow: inset 3px 0 0 var(--accent); }
footer { margin-top: 3.5rem; padding-top: 1.2rem; border-top: 1px solid var(--line);
         font-size: .88rem; color: var(--muted); }
footer a { margin-right: 1rem; }
"""


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def as_date(value) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def items_of(data: dict) -> list[dict]:
    items = []
    for raw in data.get("stories") or []:
        item = dict(raw)
        item["date"] = as_date(item["date"])
        item["kind"] = "story"
        items.append(item)
    for raw in data.get("books") or []:
        item = dict(raw)
        item["date"] = as_date(item["date"])
        item["kind"] = "book"
        items.append(item)
    return sorted(items, key=lambda i: (i["date"], 0 if i["kind"] == "story" else 1))


def reading_link(item: dict) -> str:
    """Where the text lives. Stories have one; books are borrowed, so none."""
    if item["kind"] == "book":
        return ""
    return item.get("link", "")


def week_html(item: dict, today: dt.date) -> str:
    date = item["date"]
    is_book = item["kind"] == "book"
    classes = "week book" if is_book else "week"
    if date == today:
        classes += " today"

    link = reading_link(item)
    title = f'<a href="{esc(link)}" {EXT}>{esc(item["title"])}</a>' if link else esc(item["title"])
    if is_book:
        tag = '<span class="tag book">Book</span>'
        meta = [esc(item["author"])]
    else:
        access = item.get("access", "library")
        tag = f'<span class="tag {access}">{access}</span>'
        meta = [esc(item["author"])]
        if item.get("country"):
            meta.append(esc(item["country"]))
        if item.get("published"):
            meta.append(str(item["published"]))
        meta.append(esc(item.get("source", "")) if access == "free" else "find it at your library")

    if item.get("post") and date <= today:
        meta.append(f'<a href="{esc(item["post"])}" class="review-link" {EXT}>review</a>')
    if item.get("discuss"):
        meta.append(f'<a href="{esc(item["discuss"])}" {EXT}>thread</a>')

    post_attr = f' data-post="{esc(item["post"])}"' if item.get("post") else ""

    return f"""
      <div class="{classes}" data-date="{date:%Y-%m-%d}" data-kind="{item["kind"]}"{post_attr}>
        <div class="date"><time datetime="{date:%Y-%m-%d}"><b>{date.day}</b><span>{date:%b}</span></time></div>
        <div>
          <p class="title">{title}{tag}</p>
          <p class="meta">{' · '.join(m for m in meta if m)}</p>
          <p class="note">{esc(item.get("note", ""))}</p>
        </div>
      </div>"""


def next_html(items: list[dict], today: dt.date, club: dict) -> str:
    upcoming = [i for i in items if i["date"] >= today]
    if not upcoming:
        return '<div class="next" id="next"><p class="what">That is the whole year. 2028 is unwritten.</p></div>'
    item = upcoming[0]
    days = (item["date"] - today).days
    when = "today" if days == 0 else ("tomorrow" if days == 1 else f"in {days} days")
    kind = "book discussion" if item["kind"] == "book" else "story"
    link = reading_link(item)
    tail = f' · <a href="{esc(link)}" {EXT}>open it</a>' if link else ""
    return f"""
    <div class="next" id="next">
      <p class="label">Next up · {when} · {kind}</p>
      <p class="what">{esc(item["title"])}</p>
      <p class="when"><time datetime="{item['date']:%Y-%m-%d}">{item["date"]:%A %-d %B}</time> · {esc(item["author"])}{tail}</p>
    </div>"""


def ics_escape(text: str) -> str:
    return (str(text).replace("\\", "\\\\").replace(";", r"\;")
            .replace(",", r"\,").replace("\n", r"\n"))


def ics_fold(line: str) -> str:
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    out, chunk, limit = [], b"", 75
    for byte in raw:
        chunk += bytes([byte])
        if len(chunk) >= limit:
            out.append(chunk)
            chunk, limit = b"", 74
    if chunk:
        out.append(chunk)
    return "\r\n ".join(c.decode("utf-8", "ignore") for c in out)


def build_ics(items: list[dict], data: dict) -> str:
    club = data["club"]
    year = data["year"]
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        f"PRODID:-//{club['name']}//{year}//EN",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        f"X-WR-CALNAME:{ics_escape(club['name'])} {year}",
    ]
    for item in items:
        read_link = reading_link(item)
        intro = f"{item['author']}. {item.get('note', '')}".strip()
        bits = [intro]
        if item.get("post"):
            bits.append(f"Review: {item['post']}")
        if item.get("discuss"):
            bits.append(f"Thread: {item['discuss']}")
        if read_link:
            bits.append(f"Story Link: {read_link}")
        description = "\n".join(b for b in bits if b)
        url = item.get("post") or item.get("discuss") or read_link
        summary = item["title"] if item["kind"] == "story" else f"Book: {item['title']}"
        lines += [
            "BEGIN:VEVENT",
            f"UID:{item['date']:%Y%m%d}-{item['kind']}-{year}@short-story-sundays",
            f"DTSTAMP:{dt.datetime.now(dt.UTC):%Y%m%dT%H%M%SZ}",
            f"DTSTART;VALUE=DATE:{item['date']:%Y%m%d}",
            f"DTEND;VALUE=DATE:{item['date'] + dt.timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{ics_escape(summary)}",
            f"DESCRIPTION:{ics_escape(description)}",
            f"URL:{url}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(ics_fold(line) for line in lines) + "\r\n"


def render(data: dict, items: list[dict], today: dt.date) -> str:
    club = data["club"]
    quarters = {q["id"]: q for q in data["quarters"]}
    free = sum(1 for i in items if i["kind"] == "story" and i.get("access") == "free")
    stories = sum(1 for i in items if i["kind"] == "story")
    books = sum(1 for i in items if i["kind"] == "book")
    if free == stories:
        access_line = f"All {stories} stories are free to read online."
    else:
        access_line = (
            f"{free} of the {stories} stories are free to read online; the rest are a library borrow."
        )

    sections = []
    for qid, quarter in quarters.items():
        q_items = [i for i in items if i.get("quarter") == qid]
        months, seen, weeks = [], set(), []
        for item in q_items:
            key = (item["date"].year, item["date"].month)
            if key not in seen:
                seen.add(key)
                months.append((key, item["date"].strftime("%b")))
                weeks.append(f'<span class="anchor" id="m-{key[0]}-{key[1]:02d}"></span>')
            weeks.append(week_html(item, today))
        month_nav = " · ".join(
            f'<a href="#m-{y}-{m:02d}">{label}</a>' for (y, m), label in months
        )
        sections.append(f"""
    <section class="quarter" id="{qid}">
      <h3>{esc(quarter["name"])}</h3>
      <p>{esc(quarter["blurb"])}</p>
      <p class="months">{month_nav}</p>{''.join(weeks)}
    </section>""")

    jump = (
        '<a href="#next">Next up</a>'
        '<a href="#take-part">Take part</a>'
        '<a href="#year">The year</a>'
        + "".join(f'<a href="#{qid}">{qid.upper()}</a>' for qid in quarters)
    )

    payload = [
        {
            "date": item["date"].isoformat(),
            "title": item["title"],
            "author": item["author"],
            "kind": item["kind"],
            "link": reading_link(item),
        }
        for item in items
    ]
    payload_json = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")

    tiers = "".join(
        f'<li><strong>{esc(t["name"])} · {t["target"]}</strong><span>{esc(t["blurb"])}</span></li>'
        for t in data["tiers"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(club["name"])} · {data["year"]}</title>
<meta name="description" content="{stories} short stories, {books} books, {data["year"]}: one story every Sunday, one book a month.">
<style>{CSS}</style>
</head>
<body>
<main>
  <p class="kicker">{data["year"]} reading calendar</p>
  <h1>{esc(club["name"])}</h1>
  <p class="byline">A book club from <a href="{esc(club["blog"])}" {EXT}>Read With Anu</a>.</p>
  <p class="lede">One diverse short story every Sunday, and one book a month on
  tech, AI and society, without the jargon. {stories} short stories, {books} books. {access_line}</p>
  <nav class="jump" aria-label="Jump to">{jump}</nav>
  {next_html(items, today, club)}

  <h2 id="take-part">How to take part</h2>
  <ul class="tiers">{tiers}</ul>

  <h2 id="year">The year</h2>{''.join(sections)}

  <footer>
    <p><a href="{esc(club["blog"])}" {EXT}>Reviews on readwithanu.com</a>
       <a href="{esc(club.get("goodreads", "https://www.goodreads.com/anushanarasimhan"))}" {EXT}>Goodreads</a>
       <a href="https://github.com/AnushaNarasimhan/book-club/blob/main/docs/club-rules.md" {EXT}>House rules</a>
       <a href="{data["year"]}.ics">Subscribe (ICS)</a>
       <a href="https://github.com/AnushaNarasimhan/book-club" {EXT}>Source</a></p>
    <p>Every story links to a free copy: Project Gutenberg, Words Without Borders, Addá,
    or the magazine that published it. The twelve books are library picks — borrow or buy.
    Story reviews go up on Sundays; book reviews land on the last day of the month.
    Dates are in {esc(club["timezone"])}. Story, review and thread links open in a new tab.</p>
  </footer>
</main>
<script type="application/json" id="schedule-data">{payload_json}</script>
<script>{CLIENT_JS}</script>
</body>
</html>
"""


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_SCHEDULE
    data = load(path)
    items = items_of(data)
    tz = zoneinfo.ZoneInfo(data["club"]["timezone"])
    today = dt.datetime.now(tz).date()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(render(data, items, today), encoding="utf-8")
    (OUT / f"{data['year']}.ics").write_text(build_ics(items, data), encoding="utf-8")
    print(f"wrote {OUT / 'index.html'} and {OUT / (str(data['year']) + '.ics')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
