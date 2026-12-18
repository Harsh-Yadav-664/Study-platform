# Hooks, extra questions and the newer question kinds

Read AUTHORING.md first. This file adds three things on top of it.

## 1. Hooks: teach so it sticks

Every topic opens with a **hook**, shown above the notes:

```python
hook(
    picture="A dict is a coat check. You hand over your coat and get a numbered ticket; later the ticket gets your coat back instantly, no matter how many coats are hanging.",
    remember="Lookup by key is instant. Lookup by value means checking every coat.",
)
```

- `picture` (15-70 words): one everyday image, small story or analogy that makes the idea feel obvious.
  It must be *accurate*: the analogy has to map to how the thing really works, not just sound nice.
  Prefer things everyone has handled: queues at a ticket counter, a phone's contact list, a recipe,
  a library card, a train timetable, cricket scoring, a WhatsApp group, a delivery app, a shop's bill.
  No pop-culture names, no brand mascots.
- `remember` (4-25 words): the one line someone should still know in a year. A rule, not a slogan.
- Write it so a tired student reading once gets the idea. Short words. Concrete. No "In this topic".

## 2. Question kinds

All kinds from AUTHORING.md still apply (`predict`, `concept`, `review`). New ones:

- `scenario(prompt, options, answer, why, code=None)`: **real-world use**. Put the learner in a situation
  people actually hit at work, in a project, in an interview take-home or in an exam lab:
  "Your Flask endpoint returns 500 only for users with an apostrophe in their name...",
  "A teammate's notebook gets 99% accuracy on the first try...", "You must process a 6 GB CSV on an 8 GB laptop...".
  Options are plausible actions or diagnoses. Make them *new* situations, not textbook re-runs.
- `fill(prompt, code, options, answer, why, expect=None)`: code with `____` exactly once. Options are what could
  fill it. Give `expect` (what the finished code prints) whenever the code is runnable: the build runs every option,
  the marked one must print `expect`, the others must not (they may raise).
- `order(prompt, lines, why, expect=None)`: a Parsons problem. Give 4-8 lines in the **correct** order, each with its
  own indentation; the site shuffles them. Only one order may be right (avoid independent lines that could swap).
  Give `expect` when runnable.

Quality bar for every question:
- Each one tests understanding, not recall of a phrase. Someone who memorised the notes word for word but didn't
  understand should get it wrong.
- Wrong options are mistakes real people make. Never joke options. Similar length to the right one.
- Vary: numbers, names, domains (shopping cart, attendance sheet, sensor log, chat app, bank ledger, cricket stats,
  hospital queue, train booking, exam marks, e-commerce returns). Don't reuse the same example the notes used.
- Spread the right answer across A-E (the site also shuffles options, but write them unbiased anyway).
- `why` explains why the right one is right AND why the tempting wrong one is wrong, in 1-3 sentences.
- Deterministic code only (no randomness without a seed, no time, no set-of-strings ordering, no files, no network).
  In the AI/ML track, numpy and pandas are fine in runnable code; scikit-learn is fine in non-runnable code
  (no `expect`, or `concept`/`scenario`).

## 3. Extras files (adding to topics that already exist)

Don't edit existing topics in the stage files. Add to them from `<track>/extras/<same file name as the stage>.py`:

```python
from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ds-dicts": {
        "hook": hook(picture="...", remember="..."),
        "checks": [scenario(...), fill(...), predict(...)],
    },
}
```

The build appends `checks` (and optional `cards`) after the topic's own ones, so existing ids never move.
Validate while writing: `python3 -I content-src/roadmaps/check_stage.py python s02_data`.
