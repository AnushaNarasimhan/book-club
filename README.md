# Short Story Sundays & Monthly Book Club

In 2027, we will be reading one short story every Sunday, and one technical book a month, that is **52 short stories and 12 books**.

All reviews will be posted at [readwithanu.com](https://www.readwithanu.com). This repository is the calendar, the site and the automation behind it.

| Track | When | What it is for |
|---|---|---|
| **Story Sundays** | One short story reviewed every Sunday | One free story, 20–30 minutes |
| **Monthly Tech Reads** | One a month, review on last day of month| Tech, AI and society without the jargon |

More details on the announcement page: [readwithanu.com/2027-book-club/](https://www.readwithanu.com/2027-book-club/).

- **Calendar site:** published from `_site/` to GitHub Pages on every push
- **Discussion:** comments on the blog for stories, Goodreads for books
- **Source of truth:** [`schedule/2027.yaml`](schedule/2027.yaml) — one file, no database
- **How the club runs:** [docs/club-rules.md](docs/club-rules.md) — tiers, cadence, spoilers, access to the materials

## Architecture

```
schedule/2027.yaml
        │
   validate ──▶ build ──▶ _site/index.html + _site/2027.ics ──▶ GitHub Pages
        │           │
        │           └─ browser: next up, today's row, review links
        └─ rejects: a story not on a Sunday, a duplicate date, a free read
           without a link, a story without a country, a book not on the
           month's last day
```

| Path | Job |
|---|---|
| `schedule/2027.yaml` | the year: tiers, quarters, 52 stories, 12 books, every link |
| `scripts/validate_schedule.py` | the calendar's rules, enforced before anything ships |
| `scripts/build_site.py` | renders the page and the `.ics` feed |
| `tests/test_calendar.py` | 20 checks over dates, feed structure and page output |
| `.github/workflows/pages.yml` | test → validate → build → deploy on push to `main` |
| `docs/club-rules.md` | member-facing rules, linked from the site footer |

Three constraints worth knowing before changing anything:

- **One YAML is the only source of truth.** The page, the feed and the review links all
  come from it. Nothing is edited in `_site/` — it is generated and gitignored.
- **Nothing runs on a schedule.** Pages rebuilds on push. Anything that depends on today's
  date — *Next up*, the today highlight, a review link appearing — is computed in the
  browser from an embedded JSON payload, using **Asia/Kolkata** as the day boundary.
- **The feed is static.** `2027.ics` carries every event and its review URL up front;
  calendar apps surface each event on its date.

## Deploying

Pages is built by the workflow, not from a branch: merging to `main` deploys. To redeploy
without a commit:

```bash
gh workflow run pages.yml
```

The site lives at `https://anushanarasimhan.github.io/book-club/`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Short version: branch, run `pytest -q tests` and
`python scripts/validate_schedule.py`, push, open a PR — `main` does not take direct
pushes.

## Adding links as you publish

Every selection already carries its review URL, slugged from its title:

```
https://www.readwithanu.com/<slug>/
```

So *Kew Gardens* points at `https://www.readwithanu.com/kew-gardens/`, *The Cuckoo's Egg*
at `/the-cuckoos-egg/`, and *Bartleby, the Scrivener* at `/bartleby-the-scrivener/`.
Publish each review at exactly that slug and the calendar, the event feed and the blog all
agree without an edit here.

If WordPress gives a post a different slug — it appends `-2` when a slug is taken, for
instance — change that one `post:` line to match.

On the calendar the review link stays hidden until the item's date arrives: the page
computes that in the browser (Asia/Kolkata), so nothing points at a review before it
exists. The ICS feed carries the URL regardless — a feed cannot run scripts — but the
event only comes up on its date.

`discuss:` is still manual: add it once the Goodreads topic exists.

```yaml
  - date: 2027-01-10
    title: The Latch
    author: Amar Nyaupane
    country: Nepal
    quarter: q1
    access: free
    source: Words Without Borders
    link: https://wordswithoutborders.org/read/article/2014-09/the-latch/
    post: https://www.readwithanu.com/the-latch/
    # discuss: https://www.goodreads.com/topic/show/12345678
    note: "Contemporary Nepali fiction in translation. A door is a decision about who gets in."
```

The `post:` URL becomes the event's `URL` in `2027.ics`, and appears in its description
alongside the reading link, so a saved calendar entry opens the review in one click.

Then `python scripts/validate_schedule.py`, commit, push. Pages rebuilds in about a minute;
there is no workflow to trigger and nothing else to update.

## Editing the calendar

Add or move an item in `schedule/2027.yaml`, then run the validator. It refuses a
non-Sunday story, a duplicate date, a free read without a link, a story without a country,
a month with no book, or a book discussion that is not the last day of the month — the
class of
mistake that stays invisible until the Sunday it lands.

## Licence

Code — the scripts and workflows — is MIT. The calendar, notes and posts are CC BY 4.0:
reuse them, credit readwithanu.com. The stories themselves belong to their authors and
translators, and every link goes to the publisher or archive that hosts them.
