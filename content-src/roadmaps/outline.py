"""Read a track's OUTLINE.md and compare it with the written stage files.

    python3 -I content-src/roadmaps/outline.py cpp            # stages, topics, which are written
    python3 -I content-src/roadmaps/outline.py --all          # every track that has an OUTLINE.md
    python3 -I content-src/roadmaps/outline.py cpp --json     # the outline as JSON (for authoring tools)

OUTLINE.md format: `## <stage file> · <title>`, a `Goal:` line, then for each topic
`### <id> · <title> · <tier>` followed by `- cover` bullets.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

STAGE_RE = re.compile(r"^## (s\d\d_[a-z0-9_]+) · (.+)$")
TOPIC_RE = re.compile(r"^### ([a-z0-9]+(?:-[a-z0-9]+)*) · (.+) · (core|interview|mastery)$")


def parse(track: str) -> list[dict]:
    path = HERE / build.TRACKS[track][0] / "OUTLINE.md"
    stages: list[dict] = []
    cur_topic: dict | None = None
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if m := STAGE_RE.match(line):
            stages.append({"file": m.group(1), "title": m.group(2), "goal": "", "topics": []})
            cur_topic = None
        elif line.startswith("Goal:") and stages:
            stages[-1]["goal"] = line[5:].strip()
        elif m := TOPIC_RE.match(line):
            if not stages:
                raise SystemExit(f"{path}:{n}: topic before any stage")
            cur_topic = {"id": m.group(1), "title": m.group(2), "tier": m.group(3), "covers": []}
            stages[-1]["topics"].append(cur_topic)
        elif line.startswith("- ") and cur_topic is not None:
            cur_topic["covers"].append(line[2:].strip())
        elif line.startswith("### "):
            raise SystemExit(f"{path}:{n}: topic heading not in `### id · title · tier` form: {line}")
    ids = [t["id"] for s in stages for t in s["topics"]]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit(f"{path}: duplicate topic ids {dupes}")
    short = [t["id"] for s in stages for t in s["topics"] if len(t["covers"]) < 3]
    if short:
        raise SystemExit(f"{path}: topics with fewer than 3 covers: {short}")
    return stages


def written_ids(track: str) -> set[str]:
    out: set[str] = set()
    for f in build.stage_files(track):
        out |= {t["id"] for t in build.load_stage(track, f).TOPICS}
    return out


def report(track: str) -> None:
    stages = parse(track)
    done = written_ids(track)
    total = sum(len(s["topics"]) for s in stages)
    have = sum(1 for s in stages for t in s["topics"] if t["id"] in done)
    tiers = {k: sum(1 for s in stages for t in s["topics"] if t["tier"] == k) for k in ("core", "interview", "mastery")}
    print(f"{track}: {len(stages)} stages, {total} topics ({tiers['core']} core, {tiers['interview']} interview, "
          f"{tiers['mastery']} mastery), {have} written")
    for s in stages:
        w = sum(1 for t in s["topics"] if t["id"] in done)
        print(f"  {s['file']:<22} {w:>2}/{len(s['topics']):<2} {s['title']}")
    extra = done - {t["id"] for s in stages for t in s["topics"]}
    if extra:
        print(f"  written but not in the outline: {sorted(extra)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--all" in args:
        for tr in build.TRACKS:
            if (HERE / build.TRACKS[tr][0] / "OUTLINE.md").exists():
                report(tr)
    elif "--json" in args:
        print(json.dumps(parse(args[0]), indent=1, ensure_ascii=False))
    else:
        report(args[0])
