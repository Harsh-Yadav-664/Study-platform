"""Helpers for the coding-problem bank (see build.py and docs/PROBLEMS.md).

Every problem is original writing: classic problem *ideas* (two sum, LRU cache, shortest path...)
are common knowledge, but statements, stories, examples and tests here are our own. Never copy text,
examples or tests from LeetCode, Codeforces, CSES, HackerRank, GeeksforGeeks or any other site,
and never claim that a company asked a problem.

A problem reads stdin and writes stdout, so the same problem works in Python, C++ and Java.
Starters already do the reading and printing; the learner fills one function.
"""
from __future__ import annotations

import textwrap

DIFFICULTIES = ("easy", "medium", "hard")
TRACKS = ("dsa", "cp")
COMPARE = ("tokens", "float")


def md(s: str) -> str:
    return textwrap.dedent(s).strip("\n")


def code(s: str) -> str:
    return textwrap.dedent(s).strip("\n") + "\n"


def problem(
    id: str,
    title: str,
    difficulty: str,
    track: str,
    patterns: list[str],
    statement: str,
    input_format: str,
    output_format: str,
    constraints: list[str],
    hints: list[str],
    approach: str,
    complexity: str,
    starter: dict[str, str],
    solution: dict[str, str],
    tests: list[str],
    examples: int = 2,
    related: list[str] | None = None,
    compare: str = "tokens",
    big=None,
) -> dict:
    """tests: raw stdin strings. The first `examples` are shown with their outputs; the rest stay hidden.
    big: optional function returning extra stdin strings (large inputs, made with a fixed seed)."""
    return {
        "id": id,
        "title": title,
        "difficulty": difficulty,
        "track": track,
        "patterns": patterns,
        "statement": md(statement),
        "input": md(input_format),
        "output": md(output_format),
        "constraints": [md(c) for c in constraints],
        "hints": [md(h) for h in hints],
        "approach": md(approach),
        "complexity": complexity,
        "starter": {k: code(v) for k, v in starter.items()},
        "solution": {k: code(v) for k, v in solution.items()},
        "tests": [t if t.endswith("\n") else t + "\n" for t in tests],
        "examples": examples,
        "related": related or [],
        "compare": compare,
        "big": big,
    }
