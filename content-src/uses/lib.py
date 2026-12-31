"""Real-life use for every roadmap topic: where people actually use it, and a small task to try it for real.

One file per track (`<track>.py`) exports `USES = {topic_id: use(where=[...], try_it="...")}`.
`python3 -I content-src/uses/build.py` checks every file and writes src/content/uses/<track>.json.
Rules are in content-src/uses/README.md.
"""

from __future__ import annotations

import re
import textwrap


def md(text: str) -> str:
    return textwrap.dedent(text).strip()


def use(where: list[str], try_it: str) -> dict:
    """where: 2-3 concrete situations (job, project, interview, daily life) where this topic is used.
    try_it: one 10-20 minute task on the learner's own data or life that uses the topic for real."""
    return {"where": [md(w) for w in where], "tryIt": md(try_it)}


def word_count(text: str) -> int:
    return len(re.findall(r"\S+", text))


URL = re.compile(r"https?://|www\.", re.I)


def validate(track: str, uses: dict[str, dict], topic_ids: set[str]) -> list[str]:
    errors: list[str] = []
    for tid, u in uses.items():
        where = f"[{track}] {tid}"
        if tid not in topic_ids:
            errors.append(f"{where}: unknown topic id")
            continue
        items = u.get("where", [])
        if not 2 <= len(items) <= 3:
            errors.append(f"{where}: want 2-3 'where' items, got {len(items)}")
        for i, w in enumerate(items):
            n = word_count(w)
            if not 8 <= n <= 45:
                errors.append(f"{where}: where[{i}] is {n} words (want 10-40)")
            if URL.search(w):
                errors.append(f"{where}: where[{i}] has a link (none allowed)")
        n = word_count(u.get("tryIt", ""))
        if not 12 <= n <= 75:
            errors.append(f"{where}: tryIt is {n} words (want 15-70)")
        if URL.search(u.get("tryIt", "")):
            errors.append(f"{where}: tryIt has a link (none allowed)")
    missing = sorted(topic_ids - set(uses))
    if missing:
        errors.append(f"[{track}] {len(missing)} topics have no uses yet, e.g. {', '.join(missing[:5])}")
    return errors
