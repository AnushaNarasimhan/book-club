# Short Story Sundays

One short story every Sunday. One book a month, chosen so it works whether or not you
write code. In 2027 that is **40 stories and 12 books** — the last Sunday of each month
is a book week, so nobody is asked to finish a story and a book in the same seven days.

The reviews live at [readwithanu.com](https://www.readwithanu.com). This repository is
the calendar, the site and the automation behind it.

- **Calendar site:** published from `_site/` to GitHub Pages on every push
- **Weekly thread:** a GitHub Action opens one issue each Sunday at 07:00 IST
- **Source of truth:** [`schedule/2027.yaml`](schedule/2027.yaml) — one file, no database

## The year at a glance

| Quarter | Theme | Stories | Book |
|---|---|---|---|
| Q1 | Designed lives | 10 | *The Design of Everyday Things* → *Hello World* |
| Q2 | Machines at work | 10 | *The Phoenix Project* → *Co-Intelligence* |
| Q3 | Other minds | 10 | *The Immortal Life of Henrietta Lacks* → *Dreamers* |
| Q4 | Data and dignity | 10 | *Genius Makers* → *The Good Enough Job* |

Four reading tiers, so people can join at any depth: **40 stories**, **12 books**,
**both**, or **any ten selections**. Details in [docs/club-rules.md](docs/club-rules.md).

## How the automation works

```
schedule/2027.yaml
   ├── scripts/validate_schedule.py   Sundays only, 40 + 12, last Sunday is a book
   ├── scripts/build_site.py          _site/index.html + _site/2027.ics
   └── scripts/open_week.py           this week's issue title and body
```

- `.github/workflows/pages.yml` — validates the calendar, builds the site, deploys Pages
- `.github/workflows/weekly.yml` — every Sunday 01:30 UTC, opens the week's issue
  (idempotent: it checks for an existing issue with the same title first)

Story links point at Project Gutenberg or the magazine that published them. Nothing
behind a paywall, nothing unofficial, no PDFs.

## Working on it locally

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python scripts/validate_schedule.py          # check the calendar
python scripts/build_site.py                 # write _site/, open _site/index.html
python scripts/open_week.py --date 2027-01-03   # preview a thread, writes .week/body.md
```

`build_site.py` and `open_week.py` take `--schedule path/to/other-year.yaml`, so 2028 is
a copy of the file and a new year of dates.

## Publishing this repo

```bash
git init -b main
git add .
git commit -m "Book club: 2027 calendar, site and weekly automation"

gh repo create AnushaNarasimhan/book-club --public --source=. --push \
  --description "One short story every Sunday, one book a month. The 2027 calendar, site and weekly discussion automation." \
  --add-topic book-club --add-topic reading --add-topic short-stories \
  --add-topic github-pages --add-topic python

gh api --method POST repos/AnushaNarasimhan/book-club/pages -f build_type=workflow
```

The site lands at `https://anushanarasimhan.github.io/book-club/`. Pin the repo, and link
it from the profile README and from the blog.

## Editing the calendar

Add or move an item in `schedule/2027.yaml`, then run the validator. It will refuse a
non-Sunday, a duplicate date, a story without a source link, or a month with no book
discussion — which is exactly the class of mistake that is invisible until the Sunday
it lands.
