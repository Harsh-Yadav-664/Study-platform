"""Validate one stage file:  python3 -I content-src/python-roadmap/check_stage.py s01_basics"""

import importlib
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import lib  # noqa: E402

errors: list[str] = []
skills = build.known_skill_ids()
for name in sys.argv[1:]:
    mod = importlib.import_module(name)
    for t in mod.TOPICS:
        lib.validate_topic(t, mod.STAGE["no"], errors, skills)
    print(f"{name}: {len(mod.TOPICS)} topics, {sum(len(t['checks']) for t in mod.TOPICS)} checks")
if errors:
    print("\n".join("  - " + e for e in errors))
    sys.exit(1)
print("OK")
