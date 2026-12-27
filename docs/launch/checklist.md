# Launch checklist

Announce 29 December, first story 3 January, first book discussion 31 January. Everything
below has an owner: you. The repo can be ready before the accounts are, and that is the
order to do it in — the announcement fails if the link 404s.

## 27–29 December

- [ ] **Push the repo and enable Pages.** Nothing else matters until
      `readwithanu.com/book-club` resolves. Commands are in the README.
- [ ] Repo description, topics, and pin (`book-club`, plus keep `personal-library-mcp`).
- [ ] Publish the launch post ([2027-launch-post.md](2027-launch-post.md)). Check the link
      from a phone, logged out.
- [ ] Create the Goodreads group ([goodreads-group.md](goodreads-group.md)), paste the
      description and the three rules, create the first week's topic.
- [ ] Post the Slack announcement ([slack-message.md](slack-message.md)) — after the
      channel exists, and after Pages is live.
- [ ] Post to LinkedIn ([linkedin-post.md](linkedin-post.md)). Same day, same link.

## 30 December – 2 January

- [ ] Test the weekly workflow once: Actions → *Discussion threads* → Run workflow, date
      `2027-01-03`. Confirm the issue opens, then close it. Without this, the first real
      run is the first thing that can fail in public.
- [ ] Write January and February reviews in advance. Forty Fridays is a lot of Fridays;
      the buffer is what keeps February from being the month it collapses.
- [ ] Email list: set up the biweekly digest (Buttondown or similar) and add the signup
      link to the blog post. The ICS is not a substitute; most people will not subscribe
      to a calendar.
- [ ] Pin the channel message. Set the weekly post time — 09:00 works better than 07:00
      for colleagues even though the GitHub thread opens at 07:00.
- [ ] Open and pin one issue, **Start here — 2027**: the calendar link, the three rules,
      and one line on watching the repo for new threads. It is the only page a newcomer
      needs, and the only place where "how this works" is written for a non-GitHub reader.

## 3 January onwards

- [ ] Sunday: publish the story post, check the issue opened, reply to the first comment
      yourself so the thread is not empty.
- [ ] Weekly: one post, one question, no more.
- [ ] 24 January: the book thread opens on its own. Post it in Slack — a thread that is
      not announced is a thread nobody reads.

## 31 January

- [ ] The month's book thread has been open a week. Read it, reply to everyone who posted,
      and leave one question for the stragglers.
- [ ] Afterwards, write down what did not work — replies, timing, which story nobody
      discussed — while it is fresh, and change one thing for February.

## Ongoing

- [ ] **Monthly:** push something trivial once a month — a typo fix counts. GitHub
      disables scheduled workflows after 60 days without repository activity, and a quiet
      club is exactly when that happens.
- [ ] **Quarterly:** click through all 52 links. One already rotted between your list and
      the calendar; assume two a year will.
- [ ] **October:** copy `schedule/2027.yaml` to `2028.yaml`, move the dates, run
      `python scripts/validate_schedule.py schedule/2028.yaml`, and open the new year
      before anyone asks.
