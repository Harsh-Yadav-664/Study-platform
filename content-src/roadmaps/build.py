"""Build every roadmap JSON (one per track) from the stage files.

    python3 -I content-src/roadmaps/build.py          # validate + write src/content/roadmap/<track>.json
    python3 -I content-src/roadmaps/build.py --check  # validate + fail if any JSON is stale (CI)
    LF_TRACKS=python python3 -I content-src/roadmaps/build.py   # only these tracks (comma-separated), e.g. while
                                                                # another track's folder is still being written

Each track is a folder here: stage files named sNN_*.py (each exports STAGE and TOPICS)
and an optional media.py (exports MEDIA). Topic ids must be unique across all tracks.
"""

from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import re
import sys
from types import ModuleType

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT_DIR = ROOT / "src" / "content" / "roadmap"
SKILLS_DIR = ROOT / "src" / "content" / "skills"

# Track id -> (folder, language label). Add a track here and in src/content/tracks.ts.
# The language is what the track's snippets run as (a check can override it with lang=...).
TRACKS: dict[str, tuple[str, str]] = {
    "python": ("python", "python"),
    "ai-ml": ("ai-ml", "python"),
    "cpp": ("cpp", "cpp"),
    "java": ("java", "java"),
    "dsa": ("dsa", "python"),
    "cp": ("cp", "cpp"),
}

# Optional: limit the build to some tracks (comma-separated ids in LF_TRACKS).
_only = [t.strip() for t in os.environ.get("LF_TRACKS", "").split(",") if t.strip()]
if _only:
    unknown = [t for t in _only if t not in TRACKS]
    if unknown:
        raise SystemExit(f"LF_TRACKS names unknown tracks: {unknown}")
    TRACKS = {k: v for k, v in TRACKS.items() if k in _only}

sys.path.insert(0, str(HERE))
import lib  # noqa: E402
import clips  # noqa: E402
import mediakit  # noqa: E402


def load(path: pathlib.Path, name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def known_skill_ids() -> set[str]:
    text = "\n".join(p.read_text() for p in SKILLS_DIR.glob("*.ts"))
    ids = set(re.findall(r'skill:\s*{\s*id:\s*"([a-z0-9-]+)"', text))
    consts = dict(re.findall(r'const (\w+) = "([a-z0-9-]+)"', text))
    for name in re.findall(r"skill:\s*{\s*id:\s*(\w+),", text):
        if name in consts:
            ids.add(consts[name])
    return ids


def stage_files(track: str) -> list[pathlib.Path]:
    folder = HERE / TRACKS[track][0]
    return sorted(folder.glob("s[0-9][0-9]_*.py"))


def load_extras(track: str, f: pathlib.Path, errors: list[str]) -> dict:
    """extras/<stage file name>.py, if present, exports EXTRAS = {topic_id: {"hook": ..., "checks": [...], "cards": [...]}}."""
    xf = HERE / TRACKS[track][0] / "extras" / f.name
    if not xf.exists():
        return {}
    mod = load(xf, f"roadmap_{track.replace('-', '_')}_x_{f.stem}")
    ex = getattr(mod, "EXTRAS", None)
    if not isinstance(ex, dict):
        errors.append(f"[{track}] {xf.name}: EXTRAS must be a dict")
        return {}
    return ex


def load_stage(track: str, f: pathlib.Path) -> ModuleType:
    return load(f, f"roadmap_{track.replace('-', '_')}_{f.stem}")


def build_track(track: str, skills: set[str], seen: dict[str, str], errors: list[str]) -> dict | None:
    folder = HERE / TRACKS[track][0]
    lib.set_language(TRACKS[track][1])
    stages = []
    ids: set[str] = set()
    media_file = folder / "media.py"
    media: dict[str, list[dict]] = load(media_file, f"roadmap_{track.replace('-', '_')}_media").MEDIA if media_file.exists() else {}
    loaded = []
    for f in stage_files(track):
        mod = load_stage(track, f)
        extra = load_extras(track, f, errors)
        if extra:
            lib.merge_extras(mod.TOPICS, extra, errors, f"[{track}] {f.stem} extras")
        loaded.append(mod)
        # A stage file may carry its own diagrams (MEDIA = {topic_id: [...]}) instead of media.py.
        for tid, items in getattr(mod, "MEDIA", {}).items():
            if tid in media:
                errors.append(f"[{track}] {f.stem}: diagrams for {tid} are in both media.py and the stage file")
            media[tid] = items
    # Videos may live in their own file (VIDEOS = {topic_id: [video(...), ...]}), added after any diagrams.
    videos_file = folder / "videos.py"
    if videos_file.exists():
        for tid, items in load(videos_file, f"roadmap_{track.replace('-', '_')}_videos").VIDEOS.items():
            media[tid] = media.get(tid, []) + items
    clips.apply(media, errors)
    # Compile and run every C++/Java snippet up front, in parallel (Python ones run inline).
    lib.prefetch([sn for mod in loaded for t in mod.TOPICS for sn in lib.snippets_of(t)])
    for mod in loaded:
        st = dict(mod.STAGE)
        no = st["no"]
        for t in mod.TOPICS:
            if t["id"] in seen:
                errors.append(f"[{track}] duplicate topic id {t['id']} (also in {seen[t['id']]})")
            seen[t["id"]] = track
            ids.add(t["id"])
            lib.validate_topic(t, no, errors, skills)
            t["media"] = media.get(t["id"], [])
        st["topics"] = mod.TOPICS
        stages.append(st)
    mediakit.validate(media, ids, errors)
    nums = [s["no"] for s in stages]
    if nums != sorted(set(nums)):
        errors.append(f"[{track}] stage numbers must be unique and ordered: {nums}")
    if not stages:
        errors.append(f"[{track}] has no stage files")
        return None
    return {"version": 1, "track": track, "language": TRACKS[track][1], "stages": stages}


def summary(data: dict) -> str:
    stages = data["stages"]
    topics = [t for s in stages for t in s["topics"]]
    media = [m for t in topics for m in t["media"]]
    return (
        f"{len(stages)} stages, {len(topics)} topics, {sum(len(t['interview']) for t in topics)} interview cards, "
        f"{sum(len(t['checks']) for t in topics)} checks (all predict answers executed), "
        f"{sum(1 for t in topics if t.get('hook'))} hooks, "
        f"{sum(m['kind'] == 'diagram' for m in media)} diagrams, {sum(m['kind'] == 'video' for m in media)} videos"
    )


def main() -> int:
    check = "--check" in sys.argv
    errors: list[str] = []
    skills = known_skill_ids()
    seen: dict[str, str] = {}
    built = {track: build_track(track, skills, seen, errors) for track in TRACKS}
    if errors:
        print("Roadmap content has problems:")
        for e in errors:
            print("  -", e)
        return 1
    if lib.skipped_missing:
        print(f"WARNING: {len(lib.skipped_missing)} checks were NOT run because a package is missing here "
              "(LF_SKIP_MISSING_MODULES=1). CI runs them.")
    stale = False
    for track, data in built.items():
        assert data is not None
        out = OUT_DIR / f"{track}.json"
        text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
        if check:
            if not out.exists() or out.read_text() != text:
                print(f"{out.relative_to(ROOT)} is out of date. Run: npm run roadmap:build")
                stale = True
            else:
                print(f"Roadmap {track} OK:", summary(data))
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text)
            print("Wrote", out.relative_to(ROOT), "-", summary(data))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
