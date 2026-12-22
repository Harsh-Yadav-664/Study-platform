"""Diagrams and videos for competitive programming topics. Helpers and rules: ../mediakit.py
Videos: add only after checking the YouTube id and watching the part you clip (see AGENTS.md)."""

from __future__ import annotations

from mediakit import arrow, box, diagram

MEDIA = {
    "cp-start-verdicts": [
        diagram(
            "What a verdict usually means",
            "Guess the cause from the verdict and the test number before changing code.",
            [
                box("sub", "submission", 0, 1, "compiled and run", "name"),
                box("ac", "AC", 1, 0, "all tests pass", "accent"),
                box("wa", "WA", 2, 0, "edge case, overflow", "plain"),
                box("tle", "TLE", 2, 1, "complexity or slow I/O", "plain"),
                box("mle", "MLE", 2, 2, "arrays too big", "plain"),
                box("re", "RE", 1, 2, "out of bounds, stack", "plain"),
            ],
            [arrow("sub", "ac"), arrow("sub", "wa"), arrow("sub", "tle"), arrow("sub", "mle"), arrow("sub", "re")],
        ),
    ],
}
