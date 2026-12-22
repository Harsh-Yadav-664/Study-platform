"""Diagrams and videos for DSA roadmap topics. Helpers and rules: ../mediakit.py
Videos: add only after checking the YouTube id and watching the part you clip (see AGENTS.md)."""

from __future__ import annotations

from mediakit import arrow, box, diagram

MEDIA = {
    "algo-start-approach": [
        diagram(
            "Six steps for any problem",
            "Understand before solving; say the brute force; remove its repeated work; then test and state the cost.",
            [
                box("c", "clarify", 0, 0, "size, edges, output", "name"),
                box("e", "examples", 1, 0, "two by hand", "plain"),
                box("b", "brute force", 2, 0, "simple and correct", "plain"),
                box("o", "optimise", 3, 0, "remove repeated work", "accent"),
                box("t", "test", 3, 1, "dry-run edge cases", "plain"),
                box("x", "complexity", 2, 1, "time and space", "object"),
            ],
            [arrow("c", "e"), arrow("e", "b"), arrow("b", "o"), arrow("o", "t"), arrow("t", "x")],
        ),
    ],
    "algo-start-big-o": [
        diagram(
            "Limits to complexity (about 1 second)",
            "Read n first. At roughly 10⁸ simple steps per second, each limit points at a family of algorithms.",
            [
                box("n20", "n ≤ 20", 0, 0, "O(2ⁿ · n)", "name"),
                box("n500", "n ≤ 500", 1, 0, "O(n³)", "name"),
                box("n5k", "n ≤ 5000", 2, 0, "O(n²)", "name"),
                box("n1e6", "n ≤ 10⁶", 3, 0, "O(n log n)", "name"),
                box("n1e18", "n ≤ 10¹⁸", 4, 0, "O(log n), maths", "accent"),
            ],
            [arrow("n20", "n500"), arrow("n500", "n5k"), arrow("n5k", "n1e6"), arrow("n1e6", "n1e18")],
        ),
    ],
}
