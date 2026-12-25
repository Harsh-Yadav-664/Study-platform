"""Build the coding-problem bank.

    python3 -I content-src/problems/build.py           # check every problem and write src/content/problems/*.json
    python3 -I content-src/problems/build.py --check   # check only
    LF_PROBLEMS=two-sum,lru-cache python3 -I ...       # only these problems (while writing them)

Each problem file pNN_*.py exports PROBLEMS (built with plib.problem). For every problem:
- the Python solution is run on every test, and its output becomes the expected output;
- the C++ (g++ -std=c++20 -O2) and Java (JDK 21) solutions must print the same on every test;
- the three starters must compile and run on the first example without crashing.
Results are cached by content hash in ~/.cache/logicforge/problem-cache.json.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import gzip
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plib  # noqa: E402

ROOT = HERE.parent.parent
OUT = ROOT / "src" / "content" / "problems"
CACHE = pathlib.Path(os.environ.get("LF_PROBLEM_CACHE", pathlib.Path.home() / ".cache" / "logicforge" / "problem-cache.json"))
LANGS = ("python", "cpp", "java")
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
RUN_TIMEOUT = 10
MAX_TEST_BYTES = 400_000


def load_problems() -> list[dict]:
    out = []
    for f in sorted(HERE.glob("p[0-9][0-9]_*.py")):
        spec = importlib.util.spec_from_file_location(f"problems_{f.stem}", f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for p in mod.PROBLEMS:
            p["_file"] = f.name
            out.append(p)
    only = os.environ.get("LF_PROBLEMS")
    if only:
        keep = set(only.split(","))
        out = [p for p in out if p["id"] in keep]
    return out


def h(*parts: str) -> str:
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:24]


class Runner:
    """Compiles once, then runs the program on each stdin. Errors come back as 'Error: ...' strings."""

    def __init__(self, lang: str, source: str):
        self.lang = lang
        self.dir = tempfile.mkdtemp(prefix="lf-pb-")
        self.error: str | None = None
        if lang == "python":
            pathlib.Path(self.dir, "main.py").write_text(source)
            self.cmd = [sys.executable, "-I", "main.py"]
        elif lang == "cpp":
            pathlib.Path(self.dir, "main.cpp").write_text(source)
            r = subprocess.run(["g++", "-std=c++20", "-O2", "-o", "main", "main.cpp"], cwd=self.dir, capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                self.error = "CompileError: " + r.stderr[:1500]
            self.cmd = ["./main"]
        else:
            pathlib.Path(self.dir, "Main.java").write_text(source)
            r = subprocess.run(["javac", "-encoding", "UTF-8", "Main.java"], cwd=self.dir, capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                self.error = "CompileError: " + r.stderr[:1500]
            self.cmd = ["java", "-Xss64m", "-cp", ".", "Main"]

    def run(self, stdin: str) -> str:
        if self.error:
            return "Error: " + self.error
        try:
            r = subprocess.run(self.cmd, cwd=self.dir, input=stdin, capture_output=True, text=True, timeout=RUN_TIMEOUT)
        except subprocess.TimeoutExpired:
            return "Error: Timeout"
        if r.returncode != 0:
            return "Error: Runtime " + r.stderr.strip().splitlines()[-1][:300] if r.stderr.strip() else "Error: Runtime exit " + str(r.returncode)
        return r.stdout


def same(a: str, b: str, mode: str) -> bool:
    ta, tb = a.split(), b.split()
    if mode == "tokens":
        return ta == tb
    if len(ta) != len(tb):
        return False
    for x, y in zip(ta, tb):
        if x == y:
            continue
        try:
            fx, fy = float(x), float(y)
        except ValueError:
            return False
        if abs(fx - fy) > 1e-6 * max(1.0, abs(fy)):
            return False
    return True


def validate_shape(p: dict, errors: list[str], seen: set[str]) -> None:
    w = f"{p.get('_file')}:{p.get('id')}"
    if not ID_RE.match(p["id"]):
        errors.append(f"{w}: bad id")
    if p["id"] in seen:
        errors.append(f"{w}: duplicate id")
    seen.add(p["id"])
    if p["difficulty"] not in plib.DIFFICULTIES:
        errors.append(f"{w}: difficulty must be one of {plib.DIFFICULTIES}")
    if p["track"] not in plib.TRACKS:
        errors.append(f"{w}: track must be one of {plib.TRACKS}")
    if p["compare"] not in plib.COMPARE:
        errors.append(f"{w}: compare must be one of {plib.COMPARE}")
    for lang in LANGS:
        if not p["starter"].get(lang) or not p["solution"].get(lang):
            errors.append(f"{w}: needs a {lang} starter and solution")
    if not 2 <= len(p["hints"]) <= 4:
        errors.append(f"{w}: give 2-4 hints")
    if len(p["tests"]) < 6:
        errors.append(f"{w}: give at least 6 tests (edge cases included)")
    if not 1 <= p["examples"] <= min(3, len(p["tests"])):
        errors.append(f"{w}: examples must be 1-3")
    if not p["patterns"]:
        errors.append(f"{w}: give at least one pattern")
    if len(p["statement"].split()) < 25:
        errors.append(f"{w}: statement is too short")
    if len(p["approach"].split()) < 60:
        errors.append(f"{w}: approach is too short (explain the idea, why it works and the complexity)")
    for i, t in enumerate(p["tests"]):
        if len(t.encode()) > MAX_TEST_BYTES:
            errors.append(f"{w}: test {i} is over {MAX_TEST_BYTES} bytes")


def check_problem(p: dict, cache: dict) -> tuple[dict, list[str]]:
    """Returns (built problem, errors)."""
    w = f"{p['_file']}:{p['id']}"
    errs: list[str] = []
    tests = list(p["tests"])
    if p["big"]:
        tests += [t if t.endswith("\n") else t + "\n" for t in p["big"]()]
    key = h(json.dumps(p["solution"], sort_keys=True), json.dumps(p["starter"], sort_keys=True), json.dumps(tests), p["compare"])
    hit = cache.get(p["id"])
    if hit and hit.get("key") == key:
        expected = hit["expected"]
    else:
        runners = {lang: Runner(lang, p["solution"][lang]) for lang in LANGS}
        expected = [runners["python"].run(t) for t in tests]
        for i, out in enumerate(expected):
            if out.startswith("Error:"):
                errs.append(f"{w}: python solution failed on test {i}: {out[:300]}")
        for lang in ("cpp", "java"):
            for i, t in enumerate(tests):
                got = runners[lang].run(t)
                if not expected[i].startswith("Error:") and not same(got, expected[i], p["compare"]):
                    errs.append(f"{w}: {lang} solution differs from python on test {i}: got {got[:120]!r}, want {expected[i][:120]!r}")
                    break
        for lang in LANGS:
            out = Runner(lang, p["starter"][lang]).run(tests[0])
            if out.startswith("Error: CompileError") or out.startswith("Error: Runtime"):
                errs.append(f"{w}: {lang} starter doesn't compile or crashes: {out[:400]}")
        if not errs:
            cache[p["id"]] = {"key": key, "expected": expected}
    for i, t in enumerate(tests):
        if len(t.encode()) > MAX_TEST_BYTES:
            errs.append(f"{w}: test {i} is over {MAX_TEST_BYTES} bytes")
    built = {k: v for k, v in p.items() if k not in ("_file", "big", "tests")}
    built["cases"] = [{"input": t, "output": o.strip()} for t, o in zip(tests, expected)]
    return built, errs


BIG_INPUT = 20_000  # a test this big is a "large" test; only the first large test of each problem ships
HASH_OUTPUT = 2_000  # longer expected outputs ship as a hash of their tokens (keeps the repo small)


def shipped_cases(b: dict) -> list[dict]:
    out, big = [], 0
    for c in b["cases"]:
        if len(c["input"]) > BIG_INPUT:
            big += 1
            if big > 1:
                continue
        o = c["output"]
        if len(o) > HASH_OUTPUT and b["compare"] == "tokens":
            toks = o.split()
            o = {"sha256": hashlib.sha256(" ".join(toks).encode()).hexdigest(), "tokens": len(toks)}
        out.append({"input": c["input"], "output": o})
    return out


def write_outputs(built: list[dict], out: pathlib.Path = OUT) -> None:
    """index.json: what the problem list and page show. solutions.json: approach and reference code,
    shown on request. cases/<id>.json.gz: every test (hidden from the browser), one file per problem."""
    out.mkdir(parents=True, exist_ok=True)
    cases_dir = out / "cases"
    cases_dir.mkdir(exist_ok=True)
    for old in cases_dir.glob("*.json.gz"):
        old.unlink()
    public, sols = [], {}
    for b in built:
        pub = {k: v for k, v in b.items() if k not in ("approach", "solution", "cases")}
        pub["examples"] = b["cases"][: b["examples"]]
        cases = shipped_cases(b)
        pub["testCount"] = len(cases)
        public.append(pub)
        sols[b["id"]] = {"approach": b["approach"], "solution": b["solution"]}
        raw = json.dumps(cases, ensure_ascii=False, separators=(",", ":")).encode()
        (cases_dir / f"{b['id']}.json.gz").write_bytes(gzip.compress(raw, 9, mtime=0))
    (out / "index.json").write_text(json.dumps(public, ensure_ascii=False, indent=1) + "\n")
    (out / "solutions.json").write_text(json.dumps(sols, ensure_ascii=False, indent=1) + "\n")
    stale = out / "hidden.json"
    if stale.exists():
        stale.unlink()


def main() -> None:
    check_only = "--check" in sys.argv
    problems = load_problems()
    errors: list[str] = []
    seen: set[str] = set()
    for p in problems:
        validate_shape(p, errors, seen)
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    workers = int(os.environ.get("LF_RUN_WORKERS", max(2, os.cpu_count() or 2)))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda p: check_problem(p, cache), problems))
    for _, e in results:
        errors += e
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache))
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    if os.environ.get("LF_PROBLEMS"):
        print(f"OK: {len(problems)} problems checked (partial run, nothing written)")
        return
    built = [b for b, _ in results]
    if not check_only:
        write_outputs(built)
    else:
        # The committed JSON must be what these sources build.
        import filecmp

        tmp = pathlib.Path(tempfile.mkdtemp(prefix="lf-pb-out-"))
        write_outputs(built, tmp)
        names = ["index.json", "solutions.json"] + [f"cases/{b['id']}.json.gz" for b in built]
        def same_file(n: str) -> bool:
            a, b = tmp / n, OUT / n
            if not b.exists():
                return False
            if n.endswith(".gz"):
                # Compare what's inside: gzip headers differ between Python versions.
                return gzip.decompress(a.read_bytes()) == gzip.decompress(b.read_bytes())
            return filecmp.cmp(a, b, shallow=False)

        stale = [n for n in names if not same_file(n)]
        extra = sorted({f"cases/{f.name}" for f in (OUT / "cases").glob("*.json.gz")} - set(names))
        if stale or extra:
            print("src/content/problems is out of date; run npm run problems:build. Differs: " + ", ".join((stale + extra)[:10]))
            raise SystemExit(1)
    diff = {d: sum(b["difficulty"] == d for b in built) for d in plib.DIFFICULTIES}
    print(f"{'Checked' if check_only else 'Wrote'} {len(built)} problems ({diff['easy']} easy, {diff['medium']} medium, {diff['hard']} hard), "
          f"{sum(len(b['cases']) for b in built)} tests, each solved in Python, C++ and Java")


if __name__ == "__main__":
    main()
