# Writing a roadmap (any track)

Each track has a folder here (`python/`, `ai-ml/`) with stage files `sNN_<name>.py` and a `media.py`. Check one stage while writing: `python3 -I content-src/roadmaps/check_stage.py <track> sNN_<name>`. Build all: `npm run roadmap:build`. AI/ML topic ids start with `ai-`; its predict snippets may use numpy, pandas and scikit-learn (seeded, printing plain values).

The roadmap covers Python from zero to interview level to mastery. Every topic has two views:
a **brief** view for people short on time and an **in-depth** view for people who want everything.
Both must cover every point in `covers`; the brief one just says each point in a line.

## Voice (this matters more than anything)
- Plain, direct, friendly. Short sentences. No filler ("In this section we will..."), no hype, no emoji.
- Never repeat the same point twice in a topic. Never restate the title as a sentence.
- Concrete over abstract: show a 2-6 line code example rather than describing it.
- Markdown only: `**bold**` for key terms, `inline code`, fenced ```python blocks, `-` bullets. No headings above `###`.
- Original writing only. Do not copy text from books, blogs, LeetCode, GeeksforGeeks, InterviewBit or similar.
  Python docs (PSF licence) and PEPs may be paraphrased.
- Target Python 3.12+ and mention newer features (3.13/3.14) only where they matter, marked with the version.

## Brief (60-160 words)
Bullets. Each bullet is one must-know fact or rule, with a tiny inline example where it helps.
End with one bullet starting `**Trap:**` naming the most common mistake.

## Deep (300-800 words)
Explain how it really works, then 1-3 worked code examples (with the output in a comment),
edge cases and gotchas, and one short "Use it when" line. Use `###` subheadings only if the topic needs them.

## Interview cards (3-6 per topic)
`card(q, a, twists=[...], trap=...)`.
- `q`: how a typical interviewer asks it. `a`: the answer a strong candidate gives, 1-4 sentences.
- `twists`: the same knowledge asked in a reworded, indirect or trickier way: "what would break if...",
  "which is NOT true", a code snippet where the concept hides, a follow-up that goes one level deeper.
  At least 2 twists per topic overall; most cards should have 1-2.
- `trap=True` for classic trick questions.

## Checks (2-4 per topic)
- `predict(code, options, answer, why)`: the build EXECUTES the code; the marked option must equal what Python prints,
  stripped, with lines joined by `\n`. If the code raises, the option is `"Error: TypeError"` (exception class name),
  preceded by any printed lines and a newline. Keep snippets short and deterministic (no randomness, time, ids, set
  ordering of strings, file or network access).
- `concept(prompt, options, answer, why)`: a conceptual MCQ.
- `review(prompt, code, options, answer, why)`: **"An AI wrote this"**. Show plausible AI-written code with a real
  problem (edge case, mutable default, wrong complexity, resource leak, security issue, off-by-one...). Options name
  candidate problems ("Line 3: ...") and may include "Nothing is wrong" (sometimes the right answer, rarely).
  Include at least one `review` check in every topic where code is natural. Learners love these; make them realistic.
- Options are short. Wrong options are plausible mistakes, not jokes. `why` is 1-3 sentences.

## Fields
`topic(id, title, tier, yield_, brief_min, deep_min, covers, brief, deep, interview, checks, skill=None, docs=None)`
- `tier`: `core` (needed to write working Python), `interview` (standard interview depth), `mastery` (beyond).
- `yield_`: 3 = asked/used constantly, 2 = often, 1 = occasionally.
- `brief_min` 3-10; `deep_min` 12-45 (reading + checks).
- `skill`: an existing practice skill id if one teaches this (see list in your brief), else omit.
- `docs`: the most relevant https://docs.python.org/3/... URL (or PEP URL).

## Example
```python
from lib import card, concept, md, predict, review, topic

STAGE = {"no": 1, "id": "basics", "title": "Basics", "goal": "Write small programs with values, decisions and loops."}

TOPICS = [
    topic(
        "basics-numbers", "Numbers and arithmetic", "core", 3, 4, 18,
        covers=["int and float", "/ vs // vs %", "** and pow", "negative floor division", "round() and banker's rounding", "int() truncates"],
        brief=md("""
            - `int` is exact and unbounded; `float` is a 64-bit decimal approximation.
            - `/` always returns a float: `6 / 3` is `2.0`. `//` floors, `%` is the remainder.
            - `-7 // 2` is `-4`: floor goes toward negative infinity.
            - `**` is power: `2 ** 10` is `1024`.
            - `round(2.5)` is `2`: ties go to the even number.
            - **Trap:** `int(2.9)` is `2`. It truncates, it doesn't round.
        """),
        deep=md(\"\"\" ... 300-800 words ... \"\"\"),
        interview=[
            card("What's the difference between `/` and `//`?",
                 "`/` is true division and always returns a float. `//` is floor division: it rounds down toward negative infinity, so `-7 // 2` is `-4`.",
                 twists=["Why does `-7 // 2` give `-4` and not `-3`?"]),
        ],
        checks=[
            predict("print(7 // 2, -7 // 2, 7 % -2)", ["3 -4 -1", "3 -3 1", "3 -4 1", "3.5 -3.5 1"], 0,
                    "`//` floors toward negative infinity, and `%` takes the sign of the divisor."),
            review("An AI wrote this to split a bill evenly. What's wrong?",
                   "def share(total, people):\n    return total // people",
                   ["Line 2: `//` drops the paise/cents, so shares don't add up", "Line 2: should use `%`", "Nothing is wrong"], 0,
                   "Floor division throws away the fraction. Use `/` and round for display, or work in integer cents."),
        ],
        skill="py-basics",
        docs="https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex",
    ),
]
```

## C++, Java, DSA and competitive programming tracks
Each track's full topic list is in `<track>/OUTLINE.md`; write stages in that order and keep the ids.
`python3 -I content-src/roadmaps/outline.py --all` shows what is written against each outline.

| track | folder | snippets run as | topic ids |
|---|---|---|---|
| C++ | `cpp/` | C++20, `g++ -std=c++20 -O2` | `cpp-…` |
| Java | `java/` | Java 21, `java Main.java` | `java-…` |
| DSA | `dsa/` | Python (checks may set `lang="cpp"` or `lang="java"`) | `algo-…` |
| Competitive programming | `cp/` | C++20 | `cp-…` |

The build needs `g++` (13+) and a JDK 21+ on PATH. Compiled snippets run in parallel and their results are
cached in `~/.cache/logicforge/run-cache.json` (keyed by language, compiler version and code), so rebuilding
is fast; `LF_NO_RUN_CACHE=1` turns the cache off. C++/Java snippets get 10 s (Java 30 s) and no environment.

### Writing C++ and Java snippets
- A snippet without `main` is wrapped: C++ gets `#include <bits/stdc++.h>`, `using namespace std;` and
  `int main() { … }`; Java gets `import java.util.*` (plus `function` and `stream`) and a `Main` class with
  `public static void main(String[] args) throws Exception { … }`. If the snippet declares functions,
  classes or structs, write the whole program with its own `main` (and includes) instead.
- For the C++ track, write `std::` explicitly in teaching code (the wrapper's `using namespace std;` is only
  a convenience); in the CP track, contest style without `std::` is fine.
- Error options: `"Error: CompileError"` when it doesn't compile; C++ uncaught exceptions as
  `"Error: std::out_of_range"` (the type name from `terminate`), other crashes as `"Error: RuntimeError"`;
  Java uncaught exceptions as `"Error: ArithmeticException"` (simple class name). Printed lines come first,
  as in Python.
- Never predict undefined behaviour (signed overflow, out-of-bounds reads, uninitialised values): its output
  can change with the compiler. Teach UB with `concept`/`review` checks instead.
- Avoid output that depends on `unordered_map`/`HashMap` iteration order, addresses, time or randomness.
- Read input from a string (`istringstream`, `new Scanner("…")`), never from stdin: the build gives none.
- In fenced blocks write ```cpp or ```java. In the DSA track, give a snippet in all three languages as
  consecutive fences (```python, then ```cpp, then ```java, blank lines between are fine): the site shows
  them as one example with language tabs.
- Python snippets run inside the build process with no time limit: never offer a `fill` option that loops
  forever (for example `i **= 2` from `i = 1`).
