# Real-life use for every topic

Each topic page shows **Where you'll use this** (2-3 short situations) and **Try it for real** (one small task).
Learners keep paying for a course that changes what they can do on Monday; this is where each topic says how.

Write `content-src/uses/<track>.py` (`ai-ml` is `ai_ml.py`):

```python
from lib import use

USES = {
    "ds-dicts": use(
        where=[
            "Counting how many times each word, error code or product shows up in a log or sales sheet: one pass with a dict instead of nested loops.",
            "Caching results of slow API calls by their input, so the second request is instant.",
        ],
        try_it="Export your phone's or bank's last month of transactions as CSV, read it with Python and use a dict to total your spending per merchant. Print the top 5.",
    ),
}
```

Rules:
- `where`: 2-3 items, 10-40 words each. A concrete situation people really hit: at work (backend, data, ML, testing, DevOps),
  in a side project, in an interview round or exam lab, or in daily life. Name the situation, then how this topic solves it.
  No vague lines like "used in many applications". Different domains across the items.
- `try_it`: 15-70 words. Something the learner can do in 10-20 minutes on their own laptop with their own data or life
  (their files, a CSV they can export, a small script for a real chore, a tiny feature in their own project).
  Not a textbook exercise, not "build a full app". Free tools only.
- Accurate: the use must really need or benefit from this topic. Plain words, no hype, no emoji, no links, no brand
  mascots. Original writing only.
- Check and build: `npm run uses:build` (writes src/content/uses/). `npm run content:validate` runs the check.
