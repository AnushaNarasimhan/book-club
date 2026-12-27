# Short Story Sundays

One short story every Sunday. One book a month, chosen so it works whether or not you
write code. In 2027 that is **52 stories and 12 books** — the book discussion happens on
the last Sunday evening, and its thread opens a few days early so the conversation has
room to build.

The reviews live at [readwithanu.com](https://www.readwithanu.com). This repository is
the calendar, the site and the automation behind it.

- **Calendar site:** published from `_site/` to GitHub Pages on every push
- **Threads:** a GitHub Action opens one issue per story, and one per book
- **Source of truth:** [`schedule/2027.yaml`](schedule/2027.yaml) — one file, no database

## Access, stated plainly

Of the 52 stories, **26 are free to read online** (Project Gutenberg, or the magazine that
published them) and **26 are library picks** — in copyright, in print, findable through
the search link on each entry. The calendar marks every one with a `free` or `library`
tag, because a reading club that pretends everything is free is a club that loses people
in week three.

## The year at a glance

| Quarter | Theme | Stories | Books |
|---|---|---|---|
| Q1 | Designed lives | 13 | *The Design of Everyday Things* → *Hello World* |
| Q2 | Work and its machinery | 13 | *The Phoenix Project* → *Ghost Work* |
| Q3 | Minds and evidence | 13 | *The Immortal Life of Henrietta Lacks* → *Code* |
| Q4 | Power and identity | 13 | *Atlas of AI* → *The Good Enough Job* |

Four reading tiers: **52 stories**, **12 books**, **both (64)**, or **any twelve
selections**. Details in [docs/club-rules.md](docs/club-rules.md).

## How the automation works

```
schedule/2027.yaml
   ├── scripts/validate_schedule.py   Sundays only, 52 + 12, free reads need links
   ├── scripts/build_site.py          _site/index.html + _site/2027.ics
   └── scripts/open_week.py           the threads that are due today
```

- `.github/workflows/pages.yml` — validates the calendar, builds the site, deploys Pages
- `.github/workflows/weekly.yml` — daily at 01:30 UTC (07:00 IST): opens a story thread
  on its Sunday, and a book thread three days before its discussion. Idempotent: it
  checks for an existing issue with the same title first.

## Working on it locally

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python scripts/validate_schedule.py            # check the calendar
python scripts/build_site.py                   # write _site/, open _site/index.html
python scripts/open_week.py --date 2027-01-03  # preview a story thread
python scripts/open_week.py --date 2027-01-28  # preview the January book thread
```

All three take `--schedule path/to/other-year.yaml`, so 2028 is a copy of the file and a
new year of dates.

## Publishing this repo

```bash
git init -b main
git add .
git commit -m "Book club: 2027 calendar, site and thread automation"

gh repo create AnushaNarasimhan/book-club --public --source=. --push \
  --description "One short story every Sunday, one book a month. The 2027 calendar, site and discussion automation." \
  --add-topic book-club --add-topic reading --add-topic short-stories \
  --add-topic github-pages --add-topic python

gh api --method POST repos/AnushaNarasimhan/book-club/pages -f build_type=workflow
```

The site lands at `https://anushanarasimhan.github.io/book-club/`.

## Editing the calendar

Add or move an item in `schedule/2027.yaml`, then run the validator. It refuses a
non-Sunday story, a duplicate date, a free read without a link, a month with no book, or
a book discussion that is not the last Sunday — the class of mistake that stays invisible
until the Sunday it lands.
