"""Diagrams and videos for Java roadmap topics. Helpers and rules: ../mediakit.py
Videos: add only after checking the YouTube id and watching the part you clip (see AGENTS.md)."""

from __future__ import annotations

from mediakit import arrow, box, diagram

MEDIA = {
    "java-start-why": [
        diagram(
            "How Java runs",
            "javac turns source into bytecode once. The JVM loads and verifies it, interprets it at first, "
            "and the JIT compiles hot methods to native code while the program runs.",
            [
                box("src", "Hello.java", 0, 0, "source", "name"),
                box("javac", "javac", 1, 0, "compile", "plain"),
                box("cls", "Hello.class", 2, 0, "bytecode", "object"),
                box("jvm", "JVM", 3, 0, "load, verify", "accent"),
                box("interp", "interpreter", 3, 1, "first runs", "plain"),
                box("jit", "JIT compiler", 4, 1, "hot methods", "plain"),
                box("native", "native code", 4, 2, "fast path", "accent"),
                box("gc", "garbage collector", 2, 2, "frees the heap", "muted"),
            ],
            [
                arrow("src", "javac"), arrow("javac", "cls"), arrow("cls", "jvm"),
                arrow("jvm", "interp"), arrow("interp", "jit", "profiling"), arrow("jit", "native"),
                arrow("jvm", "gc", None, True),
            ],
        ),
    ],
}
