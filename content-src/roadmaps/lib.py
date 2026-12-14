"""Authoring helpers for the Python roadmap.

Each stage file (sNN_*.py) defines STAGE (dict) and TOPICS (list of topic(...)).
build.py imports every stage, validates it, EXECUTES every predict check to
prove the marked answer is what Python really prints, and writes
src/content/roadmap/python.json.

Write original text. Do not copy from non-permissive sources.
"""

from __future__ import annotations

import contextlib
import io
import re
import textwrap

TIERS = ("core", "interview", "mastery")
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def md(s: str) -> str:
    """Dedent a triple-quoted markdown block and strip outer blank lines."""
    return textwrap.dedent(s).strip("\n")


def card(q: str, a: str, twists: list[str] | None = None, trap: bool = False) -> dict:
    """An interview flashcard.

    q: the plain question. a: the answer, 1-4 sentences of markdown.
    twists: the same question asked in a different, harder or trickier wording
    (interviewers rephrase). trap: True if it's a classic trick question.
    """
    return {"q": md(q), "a": md(a), "twists": [md(t) for t in (twists or [])], "trap": trap}


def predict(code: str, options: list[str], answer: int, why: str, prompt: str = "What does this print?") -> dict:
    """Predict the output. The marked option MUST equal real stdout (stripped).

    Use the literal string "Error: <ExceptionName>" as an option to mean the code raises.
    """
    return {"kind": "predict", "prompt": prompt, "code": md(code), "options": options, "answer": answer, "why": md(why)}


def concept(prompt: str, options: list[str], answer: int, why: str, code: str | None = None) -> dict:
    return {"kind": "concept", "prompt": md(prompt), "code": md(code) if code else None, "options": options, "answer": answer, "why": md(why)}


def review(prompt: str, code: str, options: list[str], answer: int, why: str) -> dict:
    """'An AI wrote this' item: the learner judges AI-written code.

    Options usually name a line or problem ("Line 4: ...") and may include "Nothing is wrong".
    """
    return {"kind": "review", "prompt": md(prompt), "code": md(code), "options": options, "answer": answer, "why": md(why)}


def topic(
    id: str,
    title: str,
    tier: str,
    yield_: int,
    brief_min: int,
    deep_min: int,
    covers: list[str],
    brief: str,
    deep: str,
    interview: list[dict],
    checks: list[dict],
    skill: str | None = None,
    docs: str | None = None,
) -> dict:
    """One roadmap topic.

    tier: core (needed to write working Python) | interview (standard interview depth) | mastery (beyond).
    yield_: 1-3, how often it matters in interviews and real work (3 = constantly).
    covers: the checklist of every sub-point this topic covers, so nothing is missed.
    brief: concise view, 60-160 words, bullets, the must-knows and the one trap.
    deep: in-depth view, 300-800 words, with worked examples, edge cases and when to use it.
    skill: id of an existing practice skill (ladder) if one teaches this.
    """
    return {
        "id": id,
        "title": title,
        "tier": tier,
        "yield": yield_,
        "briefMin": brief_min,
        "deepMin": deep_min,
        "covers": covers,
        "brief": md(brief),
        "deep": md(deep),
        "interview": interview,
        "checks": checks,
        "skill": skill,
        "docs": docs,
    }


# ---------------------------------------------------------------- validation

def run_snippet(code: str) -> str:
    """Run a predict snippet and return what it prints, or 'Error: Name' if it raises."""
    buf = io.StringIO()
    g: dict = {"__name__": "__main__"}
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<predict>", "exec"), g)
    except Exception as e:  # noqa: BLE001 - we report the exception type
        printed = buf.getvalue().strip()
        err = f"Error: {type(e).__name__}"
        return f"{printed}\n{err}".strip() if printed else err
    return buf.getvalue().strip()


def word_count(s: str) -> int:
    return len(re.findall(r"\S+", s))


def validate_topic(t: dict, stage_no: int, errors: list[str], skill_ids: set[str]) -> None:
    where = f"stage {stage_no} / {t.get('id')}"
    if not ID_RE.match(t["id"]):
        errors.append(f"{where}: bad id")
    if t["tier"] not in TIERS:
        errors.append(f"{where}: tier must be one of {TIERS}")
    if t["yield"] not in (1, 2, 3):
        errors.append(f"{where}: yield_ must be 1-3")
    if not (2 <= t["briefMin"] <= 20 and t["briefMin"] < t["deepMin"] <= 90):
        errors.append(f"{where}: minutes look wrong (brief 2-20, deep > brief, <= 90)")
    if len(t["covers"]) < 3:
        errors.append(f"{where}: covers needs at least 3 points")
    bw, dw = word_count(t["brief"]), word_count(t["deep"])
    if not 40 <= bw <= 220:
        errors.append(f"{where}: brief is {bw} words (want 60-160)")
    if not 250 <= dw <= 1200:
        errors.append(f"{where}: deep is {dw} words (want 300-800)")
    if len(t["interview"]) < 3:
        errors.append(f"{where}: need at least 3 interview cards")
    if sum(len(c["twists"]) for c in t["interview"]) < 2:
        errors.append(f"{where}: need at least 2 twisted wordings across cards")
    if len(t["checks"]) < 2:
        errors.append(f"{where}: need at least 2 checks")
    if t["skill"] and t["skill"] not in skill_ids:
        errors.append(f"{where}: unknown skill {t['skill']}")
    for i, c in enumerate(t["checks"]):
        cw = f"{where} check {i + 1}"
        opts = c["options"]
        if not 2 <= len(opts) <= 5 or len(set(opts)) != len(opts):
            errors.append(f"{cw}: need 2-5 distinct options")
            continue
        if not 0 <= c["answer"] < len(opts):
            errors.append(f"{cw}: answer index out of range")
            continue
        if c["kind"] == "predict":
            actual = run_snippet(c["code"])
            if actual != opts[c["answer"]].strip():
                errors.append(f"{cw}: marked answer {opts[c['answer']]!r} but Python prints {actual!r}")
            for j, o in enumerate(opts):
                if j != c["answer"] and o.strip() == actual:
                    errors.append(f"{cw}: option {j} is also correct")
