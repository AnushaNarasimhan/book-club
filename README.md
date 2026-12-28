# Short Story Sundays & Monthly Book Club

One short story every Sunday, and one book a month that closes on the last day of it.
In 2027 that is **52 stories and 12 books**.

The stories are the weekly habit: twenty to thirty minutes, free to read online, discussed
in the comments under that Sunday's post. The books are the slower track — **tech, AI and
society, without the jargon** — chosen so a reader with no engineering background gets
something real from them, and a reader with one still learns something.

| Track | When | What it is for |
|---|---|---|
| **Story Sundays** | Every Sunday | One free story, 20–30 minutes; discussion in the post's comments |
| **Monthly Tech Reads** | One a month, on the last day | Tech, AI and society without the jargon; discussion in Goodreads |

The reviews live at [readwithanu.com](https://www.readwithanu.com). This repository is
the calendar, the site and the automation behind it. Announcements and
drafts live on the blog.

- **Calendar site:** published from `_site/` to GitHub Pages on every push
- **Discussion:** comments on the blog for stories, Goodreads for books
- **Source of truth:** [`schedule/2027.yaml`](schedule/2027.yaml) — one file, no database

## Access, stated plainly

All **52 stories are free to read online** — Project Gutenberg for the classics, and Words
Without Borders, Addá, Boston Review, the Guardian or the publishing magazine for the
contemporary work. Every link was checked before the calendar shipped; the validator
refuses a story without one.

The twelve books are library picks. That is a different promise: borrow them, buy them,
or skip the month.

## Where discussion happens

Two venues, split by what is being read — never the same question in two places:

| Reading | Place | Why there |
|---|---|---|
| Weekly story | Comments on the blog post | The post is already open, and commenting needs an email, not an account |
| Monthly book | Goodreads group | Weekly cadence is wrong for a book; threads and shelves suit it |

Each post links to the book's group thread, and each group thread links back to the post.
One canonical URL per selection.

GitHub holds the calendar, the site and the code — not the conversation.

## The year at a glance

| Quarter | Theme | Stories | Books |
|---|---|---|---|
| Q1 | Designed lives | 13 | *Algorithms to Live By* → *A Guide for Thinking Humans* |
| Q2 | Work and its machinery | 13 | *The Phoenix Project* → *Ghost Work* |
| Q3 | Minds and evidence | 13 | *The Cuckoo's Egg* → *Hidden Figures* |
| Q4 | Power and identity | 13 | *Atlas of AI* → *The Good Enough Job* |

Three reading tiers: **Story Sundays** (52 stories), **Monthly Tech Reads** (12 books),
**The Complete 2027** (both, 64).
Details in [docs/club-rules.md](docs/club-rules.md).
The list spans **45 countries**, **29 of the 52 stories are by women**, and every month
pairs one story with that month's book:

| Month | Book | The story that ties in |
|---|---|---|
| Jan | *Algorithms to Live By* | *The Cop and the Anthem* — the search that never converges |
| Feb | *Hello World* | *Monopoly* — rules that govern lives once everyone plays |
| Mar | *A Guide for Thinking Humans* | *The Emperor's New Clothes* — an output nobody can verify |
| Apr | *The Phoenix Project* | *My Financial Career* — the procedure wins |
| May | *Weapons of Math Destruction* | *The Necklace* — status as a metric |
| Jun | *Ghost Work* | *Madam's Sister* — labour nobody counts |
| Jul | *The Cuckoo's Egg* | *The Birthmark* — obsession in the name of science |
| Aug | *Code* | *The Mark on the Wall* — decoding before the machine |
| Sep | *Hidden Figures* | *Miss Brill* — the credit that never arrives |
| Oct | *Atlas of AI* | *The Machine Stops* — infrastructure that owns you |
| Nov | *Invisible Women* | *The Chosen Vessel* — the myth of protection |
| Dec | *The Good Enough Job* | *Bartleby* — I would prefer not to |

## How the automation works

```
schedule/2027.yaml
   ├── scripts/validate_schedule.py   Sundays only, 52 + 12, free reads need links
   └── scripts/build_site.py          _site/index.html + _site/2027.ics
```

- `.github/workflows/pages.yml` — validates the calendar, runs the tests, builds the site,
  deploys Pages on every push. It is the only workflow: nothing runs on a schedule.

The page also keeps itself current between deploys. A JSON payload of all 64 selections
is embedded in the HTML (`#schedule-data`), and a small inline script recomputes **Next
up** and the today highlight in the reader's browser, using **Asia/Kolkata** as the day
boundary. That is why nothing here needs a nightly rebuild: the server-rendered card is
only the no-JavaScript fallback.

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
