"""Build the Python roadmap JSON from the stage files.

    python3 content-src/python-roadmap/build.py          # validate + write JSON
    python3 content-src/python-roadmap/build.py --check  # validate + fail if JSON is stale (CI)
"""

from __future__ import annotations

import importlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "src" / "content" / "roadmap" / "python.json"
SKILLS_DIR = ROOT / "src" / "content" / "skills"

sys.path.insert(0, str(HERE))
import lib  # noqa: E402
import media  # noqa: E402


def known_skill_ids() -> set[str]:
    text = "\n".join(p.read_text() for p in SKILLS_DIR.glob("*.ts"))
    ids = set(re.findall(r'skill:\s*{\s*id:\s*"([a-z0-9-]+)"', text))
    consts = dict(re.findall(r'const (\w+) = "([a-z0-9-]+)"', text))
    for name in re.findall(r"skill:\s*{\s*id:\s*(\w+),", text):
        if name in consts:
            ids.add(consts[name])
    return ids


def main() -> int:
    check = "--check" in sys.argv
    errors: list[str] = []
    skills = known_skill_ids()
    stages = []
    seen: set[str] = set()
    for f in sorted(HERE.glob("s[0-9][0-9]_*.py")):
        mod = importlib.import_module(f.stem)
        st = dict(mod.STAGE)
        no = st["no"]
        for t in mod.TOPICS:
            if t["id"] in seen:
                errors.append(f"duplicate topic id {t['id']}")
            seen.add(t["id"])
            lib.validate_topic(t, no, errors, skills)
            t["media"] = media.MEDIA.get(t["id"], [])
        st["topics"] = mod.TOPICS
        stages.append(st)
    media.validate(seen, errors)
    nums = [s["no"] for s in stages]
    if nums != sorted(set(nums)):
        errors.append(f"stage numbers must be unique and ordered: {nums}")
    if errors:
        print("Roadmap content has problems:")
        for e in errors:
            print("  -", e)
        return 1
    data = {"version": 1, "language": "python", "stages": stages}
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    topics = sum(len(s["topics"]) for s in stages)
    checks = sum(len(t["checks"]) for s in stages for t in s["topics"])
    cards = sum(len(t["interview"]) for s in stages for t in s["topics"])
    diagrams = sum(m["kind"] == "diagram" for s in stages for t in s["topics"] for m in t["media"])
    videos = sum(m["kind"] == "video" for s in stages for t in s["topics"] for m in t["media"])
    summary = (
        f"{len(stages)} stages, {topics} topics, {cards} interview cards, {checks} checks (all predict answers executed), "
        f"{diagrams} diagrams, {videos} videos"
    )
    if check:
        if not OUT.exists() or OUT.read_text() != text:
            print("src/content/roadmap/python.json is out of date. Run: python3 content-src/python-roadmap/build.py")
            return 1
        print("Roadmap OK:", summary)
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text)
    print("Wrote", OUT.relative_to(ROOT), "-", summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
