"""Check content-src/uses/<track>.py against the built roadmaps and write src/content/uses/<track>.json.

    python3 -I content-src/uses/build.py          # check and write
    python3 -I content-src/uses/build.py --check  # check only (CI)
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ROADMAPS = ROOT / "src" / "content" / "roadmap"
OUT = ROOT / "src" / "content" / "uses"
TRACKS = ["python", "ai-ml", "dsa", "cpp", "java", "cp"]

sys.path.insert(0, str(HERE))
import lib  # noqa: E402


def topic_ids(track: str) -> set[str]:
    data = json.loads((ROADMAPS / f"{track}.json").read_text(encoding="utf-8"))
    return {t["id"] for s in data["stages"] for t in s["topics"]}


def load(track: str) -> dict:
    f = HERE / f"{track.replace('-', '_')}.py"
    if not f.exists():
        return {}
    spec = importlib.util.spec_from_file_location(f"uses_{track.replace('-', '_')}", f)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod.USES


def main() -> int:
    check_only = "--check" in sys.argv
    errors: list[str] = []
    built: dict[str, dict] = {}
    for track in TRACKS:
        uses = load(track)
        errors += lib.validate(track, uses, topic_ids(track))
        built[track] = dict(sorted(uses.items()))
    if errors:
        print("\n".join(errors))
        print(f"{len(errors)} problem(s)")
        return 1
    if check_only:
        for track in TRACKS:
            f = OUT / f"{track}.json"
            want = json.dumps(built[track], ensure_ascii=False, indent=1) + "\n"
            if not f.exists() or f.read_text(encoding="utf-8") != want:
                print(f"{f.relative_to(ROOT)} is out of date: run npm run uses:build")
                return 1
        print("uses ok")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for track in TRACKS:
        (OUT / f"{track}.json").write_text(json.dumps(built[track], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{track}: {len(built[track])} topics")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
