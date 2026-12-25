# Coding problems

The problem bank at /problems: classic interview and contest problems, solved in Python, C++ or Java and graded by hidden tests.

## Legal rules

- Every problem is original writing. The classic *ideas* (pair sum, edit distance, Dijkstra) are common knowledge; statements, stories, examples, tests and titles are LogicForge's own.
- Never copy or closely paraphrase text, examples or tests from LeetCode, Codeforces, CSES, AtCoder, HackerRank, GeeksforGeeks or a book.
- Never name a company or say one asked a problem.

## Files

- `content-src/problems/plib.py`: the `problem()` helper.
- `content-src/problems/p00_examples.py`: the worked example that sets the style.
- `content-src/problems/pNN_*.py`: one file per area (arrays, graphs, DP, contest maths...).
- `content-src/problems/build.py`: runs the Python solution on every test (its output becomes the expected output), checks the C++ and Java solutions print the same, and checks the three starters compile. Results are cached in `~/.cache/logicforge/problem-cache.json`.

Output in `src/content/problems/`:

- `index.json`: what the list and problem page show (statement, examples, hints, starters). Public.
- `solutions.json`: approach and reference code, sent only when a learner asks.
- `cases/<id>.json.gz`: the tests, read on the server when grading. Only the first large test of each problem ships, and long expected outputs ship as a hash of their tokens, to keep the repo small.

## Commands

```
npm run problems:build                                   # check everything and write src/content/problems
python3 -I content-src/problems/build.py --check         # check, and that the committed files are current
LF_PROBLEMS=pair-with-target python3 -I content-src/problems/build.py   # check some problems while writing them
```

## Grading

`src/server/judge/tests.ts` runs a whole program on each test and compares tokens (or numbers with a 1e-6 tolerance when a problem sets `compare="float"`). Limits per test: C++ 2 s, Java and Python 4 s.

- Production: Judge0 (`JUDGE0_URL`), one submission per test. Language ids: Python `JUDGE0_PYTHON_LANGUAGE_ID` (71), C++ `JUDGE0_CPP_LANGUAGE_ID` (54), Java `JUDGE0_JAVA_LANGUAGE_ID` (62).
- Local demo: `LOGICFORGE_LOCAL_JUDGE=1`, requests to 127.0.0.1 only. Needs python3 (or `python` on Windows, or set `LOGICFORGE_PYTHON`), g++ and a JDK 21.
