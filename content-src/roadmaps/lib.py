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
import os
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


def scenario(prompt: str, options: list[str], answer: int, why: str, code: str | None = None) -> dict:
    """A real-world situation: "You're building X and Y happens. What do you do / what's going on?"

    Grounded in work people actually do (an API, a data job, a bug report, an interview take-home),
    not textbook trivia. Options are plausible actions or explanations.
    """
    return {"kind": "scenario", "prompt": md(prompt), "code": md(code) if code else None, "options": options, "answer": answer, "why": md(why)}


BLANK = "____"


def fill(prompt: str, code: str, options: list[str], answer: int, why: str, expect: str | None = None) -> dict:
    """Fill in the blank: `code` contains ____ exactly once; options are what could go there.

    With `expect` (what the finished code prints), the build EXECUTES the code with every option:
    the marked one must print `expect`, the others must not.
    """
    return {"kind": "fill", "prompt": md(prompt), "code": md(code), "options": options, "answer": answer, "why": md(why), "expect": expect}


def order(prompt: str, lines: list[str], why: str, expect: str | None = None) -> dict:
    """Put the lines in order (Parsons problem). Give `lines` in the CORRECT order; the site shuffles them.

    Each line keeps its own indentation. Exactly one order must be right. With `expect`, the build
    runs the lines joined by newlines and checks what they print.
    """
    return {"kind": "order", "prompt": md(prompt), "code": None, "options": list(lines), "answer": 0, "why": md(why), "expect": expect}


def hook(picture: str, remember: str) -> dict:
    """The memorable way in, shown before the notes.

    picture: 1-3 sentences. An everyday image, story or analogy that makes the idea obvious
             (a dict is a coat check: you hand over a ticket, you get your coat back instantly).
    remember: one short line to keep forever, the rule in plain words.
    """
    return {"picture": md(picture), "remember": md(remember)}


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
    hook: dict | None = None,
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
        "hook": hook,
    }


# ---------------------------------------------------------------- validation

# Local-only escape hatch: LF_SKIP_MISSING_MODULES=1 skips (and counts) checks whose code needs a
# package that isn't installed here, e.g. scikit-learn. CI never sets it, so CI still runs everything.
SKIP_MISSING = os.environ.get("LF_SKIP_MISSING_MODULES") == "1"
skipped_missing: list[str] = []


def _missing(out: str, cw: str) -> bool:
    if SKIP_MISSING and out.endswith("Error: ModuleNotFoundError"):
        skipped_missing.append(cw)
        return True
    return False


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
    h = t.get("hook")
    if h is not None:
        if not (8 <= word_count(h["picture"]) <= 90):
            errors.append(f"{where}: hook picture is {word_count(h['picture'])} words (want 15-70)")
        if not (3 <= word_count(h["remember"]) <= 30):
            errors.append(f"{where}: hook remember line is {word_count(h['remember'])} words (want 4-25)")
    for i, c in enumerate(t["checks"]):
        cw = f"{where} check {i + 1}"
        opts = c["options"]
        if c["kind"] == "order":
            validate_order(c, cw, errors)
            continue
        if c["kind"] == "fill":
            validate_fill(c, cw, errors)
            continue
        if not 2 <= len(opts) <= 5 or len(set(opts)) != len(opts):
            errors.append(f"{cw}: need 2-5 distinct options")
            continue
        if not 0 <= c["answer"] < len(opts):
            errors.append(f"{cw}: answer index out of range")
            continue
        if c["kind"] == "predict":
            actual = run_snippet(c["code"])
            if _missing(actual, cw):
                continue
            if actual != opts[c["answer"]].strip():
                errors.append(f"{cw}: marked answer {opts[c['answer']]!r} but Python prints {actual!r}")
            for j, o in enumerate(opts):
                if j != c["answer"] and o.strip() == actual:
                    errors.append(f"{cw}: option {j} is also correct")


def validate_fill(c: dict, cw: str, errors: list[str]) -> None:
    opts = c["options"]
    if not 2 <= len(opts) <= 5 or len(set(opts)) != len(opts):
        errors.append(f"{cw}: need 2-5 distinct options")
        return
    if not 0 <= c["answer"] < len(opts):
        errors.append(f"{cw}: answer index out of range")
        return
    if c["code"].count(BLANK) != 1:
        errors.append(f"{cw}: fill code must contain {BLANK} exactly once")
        return
    if c.get("expect") is None:
        return
    for j, o in enumerate(opts):
        out = run_snippet(c["code"].replace(BLANK, o))
        if _missing(out, cw):
            return
        if j == c["answer"] and out != c["expect"].strip():
            errors.append(f"{cw}: with the marked option Python prints {out!r}, not {c['expect']!r}")
        if j != c["answer"] and out == c["expect"].strip():
            errors.append(f"{cw}: option {j} ({o!r}) also prints the expected output")


def validate_order(c: dict, cw: str, errors: list[str]) -> None:
    lines = c["options"]
    if not 3 <= len(lines) <= 9:
        errors.append(f"{cw}: order needs 3-9 lines")
        return
    if len({ln.strip() for ln in lines}) != len(lines):
        errors.append(f"{cw}: order lines must be distinct (ignoring indentation)")
    if c.get("expect") is not None:
        out = run_snippet("\n".join(lines))
        if _missing(out, cw):
            return
        if out != c["expect"].strip():
            errors.append(f"{cw}: the lines in order print {out!r}, not {c['expect']!r}")


def merge_extras(topics: list[dict], extras: dict[str, dict], errors: list[str], where: str) -> None:
    """Add a hook and extra checks from an extras file (see EXTRAS.md) to topics written elsewhere.

    Extra checks are APPENDED, so existing check ids (<topic>#c<n>) never move.
    """
    by_id = {t["id"]: t for t in topics}
    for tid, ex in extras.items():
        t = by_id.get(tid)
        if t is None:
            errors.append(f"{where}: extras for unknown topic {tid}")
            continue
        if ex.get("hook"):
            if t.get("hook"):
                errors.append(f"{where}: {tid} already has a hook")
            t["hook"] = ex["hook"]
        t["checks"] = t["checks"] + list(ex.get("checks", []))
        t["interview"] = t["interview"] + list(ex.get("cards", []))
