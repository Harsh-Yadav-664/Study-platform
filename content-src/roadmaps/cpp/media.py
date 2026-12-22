"""Diagrams and videos for C++ roadmap topics. Helpers and rules: ../mediakit.py
Videos: add only after checking the YouTube id and watching the part you clip (see AGENTS.md)."""

from __future__ import annotations

from mediakit import arrow, box, diagram

MEDIA = {
    "cpp-start-toolchain": [
        diagram(
            "From main.cpp to a program",
            "Each .cpp file is preprocessed and compiled on its own into an object file; the linker joins them with libraries. "
            "Compile errors come from the middle steps, 'undefined reference' from the linker.",
            [
                box("src", "main.cpp", 0, 0, "your source", "name"),
                box("pre", "preprocessor", 1, 0, "#include, #define", "plain"),
                box("cc", "compiler", 2, 0, "types, optimise", "plain"),
                box("obj", "main.o", 3, 0, "object file", "object"),
                box("src2", "math.cpp", 0, 1, "another file", "name"),
                box("obj2", "math.o", 3, 1, "object file", "object"),
                box("lib", "libstdc++", 3, 2, "standard library", "muted"),
                box("ld", "linker", 4, 1, "resolves symbols", "accent"),
                box("exe", "app", 4, 2, "the executable", "accent"),
            ],
            [
                arrow("src", "pre"), arrow("pre", "cc"), arrow("cc", "obj"),
                arrow("src2", "obj2", "same steps", True),
                arrow("obj", "ld"), arrow("obj2", "ld"), arrow("lib", "ld"), arrow("ld", "exe"),
            ],
        ),
    ],
    "cpp-start-types-intro": [
        diagram(
            "Signed overflow vs unsigned wraparound",
            "Unsigned values wrap from 0 to the maximum by definition. Signed overflow is undefined: the compiler may assume it never happens.",
            [
                box("u0", "0u", 0, 0, "unsigned", "name"),
                box("umax", "4294967295u", 2, 0, "0u - 1 wraps here", "object"),
                box("smax", "INT_MAX", 0, 1, "2147483647", "name"),
                box("ub", "undefined", 2, 1, "INT_MAX + 1", "accent"),
            ],
            [arrow("u0", "umax", "- 1"), arrow("smax", "ub", "+ 1", True)],
        ),
    ],
}
