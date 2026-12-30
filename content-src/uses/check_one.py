"""Check one track's uses file while writing it: python3 -I content-src/uses/check_one.py <track>"""

import sys

import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

track = sys.argv[1]
errors = build.lib.validate(track, build.load(track), build.topic_ids(track))
print("\n".join(errors) or f"{track}: ok, {len(build.load(track))} topics")
raise SystemExit(1 if errors else 0)
