"""Authoring helpers for every roadmap (Python, AI/ML, C++, Java, DSA, competitive programming).

Each stage file (sNN_*.py) defines STAGE (dict) and TOPICS (list of topic(...)).
build.py imports every stage, validates it, EXECUTES every predict check (and fill/order checks
with `expect`) to prove the marked answer is what the program really prints, and writes
src/content/roadmap/<track>.json.

Snippets run in the track's language (build.py sets it). A check can name another language with
lang="cpp" | "java" | "python" (the DSA track shows Python by default and C++/Java where it matters).
C++ is compiled with g++ -std=c++20 -O2, Java runs with `java` in single-file source mode (JDK 21+).
A C++ snippet without main() is wrapped in `#include <bits/stdc++.h> / using namespace std; / int main() {...}`;
a Java snippet without `static void main` is wrapped in a Main class with java.util.* imported.

Write original text. Do not copy from non-permissive sources.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import tempfile
import textwrap
import threading
from concurrent.futures import ThreadPoolExecutor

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


LANGS = ("python", "cpp", "java")


def _with_lang(c: dict, lang: str | None) -> dict:
    """Only checks in a language other than the track's carry `lang`, so existing JSON stays the same."""
    if lang is not None:
        if lang not in LANGS:
            raise ValueError(f"unknown snippet language {lang!r}")
        c["lang"] = lang
    return c


def predict(code: str, options: list[str], answer: int, why: str, prompt: str = "What does this print?", lang: str | None = None) -> dict:
    """Predict the output. The marked option MUST equal real stdout (stripped).

    Use the literal string "Error: <ExceptionName>" as an option to mean the code raises
    (C++: "Error: std::out_of_range" for an uncaught exception, "Error: CompileError" if it does not compile;
    Java: "Error: ArithmeticException", "Error: CompileError").
    """
    return _with_lang({"kind": "predict", "prompt": prompt, "code": md(code), "options": options, "answer": answer, "why": md(why)}, lang)


def concept(prompt: str, options: list[str], answer: int, why: str, code: str | None = None, lang: str | None = None) -> dict:
    return _with_lang({"kind": "concept", "prompt": md(prompt), "code": md(code) if code else None, "options": options, "answer": answer, "why": md(why)}, lang)


def review(prompt: str, code: str, options: list[str], answer: int, why: str, lang: str | None = None) -> dict:
    """'An AI wrote this' item: the learner judges AI-written code.

    Options usually name a line or problem ("Line 4: ...") and may include "Nothing is wrong".
    """
    return _with_lang({"kind": "review", "prompt": md(prompt), "code": md(code), "options": options, "answer": answer, "why": md(why)}, lang)


def scenario(prompt: str, options: list[str], answer: int, why: str, code: str | None = None, lang: str | None = None) -> dict:
    """A real-world situation: "You're building X and Y happens. What do you do / what's going on?"

    Grounded in work people actually do (an API, a data job, a bug report, an interview take-home),
    not textbook trivia. Options are plausible actions or explanations.
    """
    return _with_lang({"kind": "scenario", "prompt": md(prompt), "code": md(code) if code else None, "options": options, "answer": answer, "why": md(why)}, lang)


BLANK = "____"


def fill(prompt: str, code: str, options: list[str], answer: int, why: str, expect: str | None = None, lang: str | None = None) -> dict:
    """Fill in the blank: `code` contains ____ exactly once; options are what could go there.

    With `expect` (what the finished code prints), the build EXECUTES the code with every option:
    the marked one must print `expect`, the others must not.
    """
    return _with_lang({"kind": "fill", "prompt": md(prompt), "code": md(code), "options": options, "answer": answer, "why": md(why), "expect": expect}, lang)


def order(prompt: str, lines: list[str], why: str, expect: str | None = None, lang: str | None = None) -> dict:
    """Put the lines in order (Parsons problem). Give `lines` in the CORRECT order; the site shuffles them.

    Each line keeps its own indentation. Exactly one order must be right. With `expect`, the build
    runs the lines joined by newlines and checks what they print.
    """
    return _with_lang({"kind": "order", "prompt": md(prompt), "code": None, "options": list(lines), "answer": 0, "why": md(why), "expect": expect}, lang)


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


# The track's language; build.py sets it before validating each track.
LANG = "python"


def set_language(lang: str) -> None:
    global LANG
    if lang not in LANGS:
        raise ValueError(f"unknown track language {lang!r}")
    LANG = lang


def check_lang(c: dict) -> str:
    return c.get("lang") or LANG


RUN_TIMEOUT_S = 10
COMPILE_TIMEOUT_S = 60
CPP_PRELUDE = "#include <bits/stdc++.h>\nusing namespace std;\nint main() {\n"
JAVA_PRELUDE = (
    "import java.util.*;\nimport java.util.function.*;\nimport java.util.stream.*;\n"
    "public class Main {\n  public static void main(String[] args) throws Exception {\n"
)


def program_source(lang: str, code: str) -> str:
    """The full program the build runs for a C++ or Java snippet (wrapped when it has no main)."""
    if lang == "cpp":
        return code if re.search(r"\bmain\s*\(", code) else CPP_PRELUDE + textwrap.indent(code, "  ") + "\n}\n"
    if lang == "java":
        return code if "static void main" in code else JAVA_PRELUDE + textwrap.indent(code, "    ") + "\n  }\n}\n"
    raise ValueError(lang)


def _toolchain(lang: str) -> str:
    try:
        cmd = ["g++", "--version"] if lang == "cpp" else ["java", "-version"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (r.stdout + r.stderr).strip().splitlines()[-1 if lang == "java" else 0]
    except (OSError, subprocess.TimeoutExpired):
        return "missing"


_TOOLCHAIN: dict[str, str] = {}
_CACHE_FILE = pathlib.Path(os.environ.get("LF_RUN_CACHE", pathlib.Path.home() / ".cache" / "logicforge" / "run-cache.json"))
_cache: dict[str, str] = {}
_cache_loaded = False


def _cache_key(lang: str, code: str) -> str:
    if lang not in _TOOLCHAIN:
        _TOOLCHAIN[lang] = _toolchain(lang)
    return hashlib.sha256(f"{lang}\0{_TOOLCHAIN[lang]}\0{code}".encode()).hexdigest()


def _load_cache() -> None:
    global _cache_loaded
    if _cache_loaded:
        return
    _cache_loaded = True
    if os.environ.get("LF_NO_RUN_CACHE") == "1":
        return
    try:
        _cache.update(json.loads(_CACHE_FILE.read_text()))
    except (OSError, ValueError):
        pass


def save_cache() -> None:
    if os.environ.get("LF_NO_RUN_CACHE") == "1" or not _cache:
        return
    try:
        _CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        _CACHE_FILE.write_text(json.dumps(_cache))
    except OSError:
        pass


_UNCAUGHT_CPP = re.compile(r"terminate called after throwing an instance of '([^']+)'")
_UNCAUGHT_JAVA = re.compile(r'Exception in thread "main" ([\w.$]+)')


def _run_compiled(lang: str, code: str) -> str:
    """Compile (C++) or launch (Java) one snippet in a temp dir with no secrets in its environment."""
    src = program_source(lang, code)
    with tempfile.TemporaryDirectory(prefix="lf-run-") as tmp:
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": tmp, "LANG": "C.UTF-8"}
        if lang == "cpp":
            (pathlib.Path(tmp) / "main.cpp").write_text(src)
            try:
                c = subprocess.run(["g++", "-std=c++20", "-O2", "-o", "main", "main.cpp"], cwd=tmp, env=env,
                                   capture_output=True, text=True, timeout=COMPILE_TIMEOUT_S)
            except subprocess.TimeoutExpired:
                return "Error: CompileError"
            if c.returncode != 0:
                return "Error: CompileError"
            cmd = ["./main"]
        else:
            (pathlib.Path(tmp) / "Main.java").write_text(src)
            cmd = ["java", "-Xshare:auto", "-XX:TieredStopAtLevel=1", "Main.java"]
        try:
            r = subprocess.run(cmd, cwd=tmp, env=env, capture_output=True, text=True, timeout=RUN_TIMEOUT_S + (20 if lang == "java" else 0))
        except subprocess.TimeoutExpired:
            return "Error: Timeout"
    out = r.stdout.strip()
    if r.returncode == 0:
        return out
    if lang == "java" and "error: compilation failed" in r.stderr:
        return "Error: CompileError"
    m = (_UNCAUGHT_CPP if lang == "cpp" else _UNCAUGHT_JAVA).search(r.stderr)
    name = m.group(1).rsplit(".", 1)[-1] if (m and lang == "java") else (m.group(1) if m else "RuntimeError")
    err = f"Error: {name}"
    return f"{out}\n{err}".strip() if out else err


def run_any(lang: str, code: str) -> str:
    if lang == "python":
        return run_snippet(code)
    if shutil.which("g++" if lang == "cpp" else "java") is None:
        raise SystemExit(f"Running {lang} checks needs {'g++' if lang == 'cpp' else 'java (JDK 21+)'} on PATH.")
    _load_cache()
    key = _cache_key(lang, code)
    if key not in _cache:
        _cache[key] = _run_compiled(lang, code)
    return _cache[key]


def snippets_of(t: dict) -> list[tuple[str, str]]:
    """Every (language, code) the validator will run for a topic, so compiled ones can run in parallel first."""
    out: list[tuple[str, str]] = []
    for c in t["checks"]:
        lang = check_lang(c)
        if c["kind"] == "predict":
            out.append((lang, c["code"]))
        elif c["kind"] == "fill" and c.get("expect") is not None and c["code"].count(BLANK) == 1:
            out += [(lang, c["code"].replace(BLANK, o)) for o in c["options"]]
        elif c["kind"] == "order" and c.get("expect") is not None:
            out.append((lang, "\n".join(c["options"])))
    return out


def prefetch(snips: list[tuple[str, str]]) -> None:
    """Run every C++/Java snippet not in the cache, many at a time."""
    todo = sorted({(lang, code) for lang, code in snips if lang != "python"})
    if not todo:
        return
    _load_cache()
    todo = [(lang, code) for lang, code in todo if _cache_key(lang, code) not in _cache]
    if todo:
        for lang in {lang for lang, _ in todo}:
            if shutil.which("g++" if lang == "cpp" else "java") is None:
                raise SystemExit(f"Running {lang} checks needs {'g++' if lang == 'cpp' else 'java (JDK 21+)'} on PATH.")
        workers = int(os.environ.get("LF_RUN_WORKERS", max(2, (os.cpu_count() or 2))))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda lc: _run_compiled(*lc), todo))
        for (lang, code), res in zip(todo, results):
            _cache[_cache_key(lang, code)] = res
    save_cache()


PY_TIMEOUT_S = 10


class SnippetTimeout(Exception):
    """A Python snippet ran longer than PY_TIMEOUT_S (most likely an endless loop)."""


def _on_alarm(signum, frame):  # noqa: ARG001 - signal handler signature
    raise SnippetTimeout()


def run_snippet(code: str) -> str:
    """Run a Python predict snippet and return what it prints, or 'Error: Name' if it raises.

    A snippet that runs past PY_TIMEOUT_S stops the build with a clear message (where the OS has
    SIGALRM, i.e. Linux and macOS, which is where CI runs)."""
    buf = io.StringIO()
    g: dict = {"__name__": "__main__"}
    timed = hasattr(signal, "SIGALRM") and threading.current_thread() is threading.main_thread()
    if timed:
        old = signal.signal(signal.SIGALRM, _on_alarm)
        signal.setitimer(signal.ITIMER_REAL, PY_TIMEOUT_S)
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<predict>", "exec"), g)
    except SnippetTimeout:
        first = code.strip().splitlines()[0] if code.strip() else ""
        raise SystemExit(f"A Python snippet ran longer than {PY_TIMEOUT_S}s (endless loop?). It starts: {first!r}") from None
    except Exception as e:  # noqa: BLE001 - we report the exception type
        printed = buf.getvalue().strip()
        err = f"Error: {type(e).__name__}"
        return f"{printed}\n{err}".strip() if printed else err
    finally:
        if timed:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)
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
            actual = run_any(check_lang(c), c["code"])
            if _missing(actual, cw):
                continue
            if actual != opts[c["answer"]].strip():
                errors.append(f"{cw}: marked answer {opts[c['answer']]!r} but the program prints {actual!r}")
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
        out = run_any(check_lang(c), c["code"].replace(BLANK, o))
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
        out = run_any(check_lang(c), "\n".join(lines))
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
