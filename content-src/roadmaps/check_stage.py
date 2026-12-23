"""Validate stage files while authoring:

    python3 -I content-src/roadmaps/check_stage.py ai-ml s03_pandas [s04_eda ...]
    python3 -I content-src/roadmaps/check_stage.py cpp s00_start      # compiles and runs every C++ check
"""

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import lib  # noqa: E402

track, names = sys.argv[1], sys.argv[2:]
errors: list[str] = []
skills = build.known_skill_ids()
lib.set_language(build.TRACKS[track][1])
for name in names:
    f = HERE / build.TRACKS[track][0] / f"{name}.py"
    mod = build.load_stage(track, f)
    extra = build.load_extras(track, f, errors)
    if extra:
        lib.merge_extras(mod.TOPICS, extra, errors, f"{name} extras")
    lib.prefetch([sn for t in mod.TOPICS for sn in lib.snippets_of(t)])
    for t in mod.TOPICS:
        lib.validate_topic(t, mod.STAGE["no"], errors, skills)
    if getattr(mod, "MEDIA", None):
        build.mediakit.validate(mod.MEDIA, {t["id"] for t in mod.TOPICS}, errors)
    print(f"{track}/{name}: {len(mod.TOPICS)} topics, {sum(len(t['checks']) for t in mod.TOPICS)} checks, "
          f"{sum(1 for t in mod.TOPICS if t.get('hook'))} hooks, kinds {sorted({c['kind'] for t in mod.TOPICS for c in t['checks']})}")
if errors:
    print("\n".join("  - " + e for e in errors))
    sys.exit(1)
print("OK")
