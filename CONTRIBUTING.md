# Contributing

This repository is the calendar for **Short Story Sundays & Monthly Book Club**: one YAML
file, a validator, a static site and an `.ics` feed. The member-facing rules live in
[docs/club-rules.md](docs/club-rules.md); this file is for changing the repository.

## Ground rules for 2027

- **`schedule/2027.yaml` is the only source of truth.** The page, the feed and the review
  links are generated from it. Never edit `_site/` — it is built and gitignored.
- **Stories are Sundays, books close the month.** A story on any other day, or a book on
  anything but the month's last day, fails the validator by design.
- **Stories must be free to read**, with an `https` link and a named source. A paywalled
  story is a different promise, not a bug to work around.
- **Say where a story is from.** `country` is required; it is what makes the "45 countries"
  claim in the README true rather than decorative.
- **Do not change the existing plan**, but feel free to suggest additions by raising an issue.
- **Raise an issue or PR for dead links.** If you find any issue with the links, please raise an issue. If you can fix it, please raise a PR.

## Flow

`main` does not accept direct pushes. Work happens on a branch and lands through a pull request:

```bash
git switch main && git pull
git switch -c calendar/february-swap

# edit, then:
python scripts/validate_schedule.py
pytest -q tests
python scripts/build_site.py     # optional: look at _site/index.html

git commit -am "Swap the February story"
git push -u origin HEAD
gh pr create --fill
```

CI runs the tests, the validator and a build on every PR; the deploy job is skipped there
by design, so a PR can never publish over the live site. Merge with **squash**, then the
branch goes away.

## Changing the calendar

If you fix any issue in the calendar or want to enhance it, run the validator after updating the code. Do not change the entries as they are handpicked.

## Changing the site

`scripts/build_site.py` renders both artefacts. After a change:

```bash
pytest -q tests                  # 20 checks: dates, feed structure, page output
python scripts/build_site.py     # then open _site/index.html
```

Add a test for anything that is easy to break silently — an anchor that must exist, a link
that must be `https`, a date rule that must hold. The existing tests are a fair template:
they assert on the built strings, not on the functions that produce them.

Keep the client-side script in mind: *Next up*, the today highlight and the review links
are recomputed in the browser from the embedded `#schedule-data` payload, so anything
date-dependent needs to work with JavaScript disabled too. The server-rendered card is the
fallback.

## Proposing a story or a book

Although the calender is filled, I'm happy to make swaps or additions based on suggestions. Open an issue with the title, author, country and a free link. What gets accepted:

- a story readable in 20–30 minutes, free and legally hosted;
- a book on tech, AI or society that a non-engineer can finish;
- something that adds a country or a perspective the year is short on.

Selection is editorial, not democratic — the year is curated, so a declined suggestion is
not a judgement of the suggestion.

## Commit messages

Imperative and specific: *"Swap the February story"*, *"Hide review links until their
date"*. One idea per commit; the PR is where context belongs.
