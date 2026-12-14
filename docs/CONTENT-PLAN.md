# LogicForge content plan: learning science, market trends, interview Qs, study material, import pipeline

Researched 2026-12-14. Every claim links to a page that was read. Licence notes are not legal advice: re-check each licence before you import.

---

## 1. Learning science: what gives the most skill per hour

1. **Retrieval beats re-reading, but only after a delay.** In Roediger & Karpicke (2006), restudying won on a test 5 minutes later. Testing won clearly at 2 days and at 1 week, and restudiers felt *more* confident while remembering less. → Make every lesson end in recall: predict, write or explain. Don't add a "re-read" button. [PubMed](https://pubmed.ncbi.nlm.nih.gov/16507066/)
2. **Keep retrieval low-stakes and give feedback.** Very low success rates give little benefit, feedback helps when early success is low, and high-pressure testing can reduce later learning. [Weinstein et al., CRPI review](https://link.springer.com/article/10.1186/s41235-017-0087-y)
3. **Spacing depends on the deadline (this is the 3-day vs 3-month switch).** The best gap between sessions is about **20–40 % of the time until the test** when the test is 1 week away, and about **5–10 %** when it is 1 year away. [Cepeda et al. 2008](https://pubmed.ncbi.nlm.nih.gov/19076480/)
   - **3 days:** review gaps of hours, i.e. same-day plus next-day passes. Cover only high-yield topics and use the densest drills (Parsons, predict-output, bug-finding).
   - **3 months:** gaps of days to weeks, scheduled per item by FSRS. Full coverage, worked examples first, then faded examples.
4. **Use FSRS for scheduling.** It tracks Difficulty, Stability and Retrievability per item and fits its parameters to each user's review history. Anki's docs say it needs fewer reviews than SM-2 for the same retention. Users set a *desired retention*: higher means more reviews. ([Anki docs](https://docs.ankiweb.net/faqs/what-spaced-repetition-algorithm)) `py-fsrs` is MIT-licensed (`pip install fsrs`): `Scheduler`, `Card`, four ratings, desired retention defaults to 0.9, and an optimizer is included. ([py-fsrs](https://github.com/open-spaced-repetition/py-fsrs)) → For crash mode, raise desired retention and cap the maximum interval at the exam date.
5. **Mix topics within a subject.** Interleaved practice beat blocked practice on a test one week later. Alternating attempts with worked examples reached mastery faster. Mixing *unrelated* subjects has no support. [CRPI review](https://link.springer.com/article/10.1186/s41235-017-0087-y)
6. **Worked examples → faded examples → solving alone.** Worked examples help novices most, programming included. Fading (removing steps gradually) prompts self-explanation. Because of the *expertise-reversal effect*, examples stop helping and can start hurting as learners improve, so they must adapt to the learner's level. [Wikipedia: worked-example effect](https://en.wikipedia.org/wiki/Worked-example_effect)
7. **Parsons problems give the same learning in less time.** In Ericson et al. 2017, the Parsons group finished practice faster than the write-code and fix-code groups, with no significant difference on posttests, including one a week later. Block-based Parsons labs took about half the time of writing the code. [Berkeley EECS-2020-88 review](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2020/EECS-2020-88.pdf)
8. **Reading and tracing come before writing.** In a seven-country study, many novices couldn't predict short programs' output. Students who wrote traces down did best, and students who left the page blank got only 50 % right. [Lister et al. ITiCSE 2004](https://www.cs.auckland.ac.nz/~j-hamer/ITiCSE04-wg.pdf) Teaching a line-by-line tracing strategy took 5–10 minutes and raised tracing scores about 15 % (p=.049, small sample). [Xie et al. 2018](https://faculty.washington.edu/ajko/papers/Xie2018TracingStrategies.pdf) → Use predict-the-output with a "memory table" scratchpad.
9. **Reviewing AI-written code works as a drill.** Across 2,636 sessions with 917 CS1 students, bugs injected into GenAI code led students to edit the code directly, with higher success on the next try. Students reported better code review, debugging and verification habits. [arXiv 2607.05068](https://arxiv.org/abs/2607.05068)
10. **Use mastery gates, and keep "deliberate practice" claims modest.** Mastery learning (reach about 90 % before moving on, then corrective work) showed about +1 SD, and tutoring plus mastery about +2 SD. Both come from a narrow evidence base. [Bloom 2-sigma](https://en.wikipedia.org/wiki/Bloom%27s_2_sigma_problem) In one meta-analysis, deliberate practice explained only about 4 % of performance variance in education and under 1 % in professions, against 26 % in games. → Practice matters, but don't promise "god tier" from hours of practice alone. [Macnamara 2014](https://pubmed.ncbi.nlm.nih.gov/24986855/)

---

## 2. Market-trend sources

| Source | What it gives | Licence / terms | Import | Refresh |
|---|---|---|---|---|
| **Stack Overflow Developer Survey** (2011–2026) | Language, framework and AI-tool usage. 2025: Python 57.9 % (+7 pts), FastAPI +5 pts. ([2025 tech](https://survey.stackoverflow.co/2025/technology/)) 2026: JS 62 %; SQL, HTML/CSS and Python 58 % each; 66 % use coding agents. ([2026 blog](https://stackoverflow.blog/2026/10/06/the-results-of-the-2026-developer-survey-are-here/)) | Data under **ODbL 1.0**, contents under **DbCL 1.0** ([survey home](https://survey.stackoverflow.co/)) | CSV from each year's "Data & files" link | Yearly (results in Jul–Oct) |
| **JetBrains/PSF Python Developers Survey** | Library usage. 2024: FastAPI 38 %, Django 35 %, Flask 34 %, pandas 80 %, NumPy 75 %, pytest 53 %, Pydantic 30 %. ([results](https://lp.jetbrains.com/python-developers-survey-2024/)) 2025 analysis: 50 % have under 2 years of experience, uv reached 11 %, Rust extensions at 33 %. ([State of Python 2025](https://blog.jetbrains.com/pycharm/2025/08/the-state-of-python-2025)) | Raw data on Google Drive. **No licence stated** ([PSF blog](https://pyfound.blogspot.com/2025/08/the-2024-python-developer-survey.html)), so use aggregate figures with attribution only. | Manual download | Yearly |
| **GitHub Octoverse 2025** | TypeScript #1 by contributors (about 2.64M), Python about 2.6M (+48 %). Python leads AI repos (about 582k). Notebook repos +75 %. | Blog content. Some metrics are public through GitHub Innovation Graph, licence not stated there. ([Octoverse](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)) | Manual: read and cite | Yearly (Oct/Nov) |
| **PyPI downloads (BigQuery)** | `bigquery-public-data.pypi.file_downloads`, `distribution_metadata` | **CC BY 4.0** ([docs.pypi.org](https://docs.pypi.org/api/bigquery/)). Free tier up to 1 TB/month. Counts are skewed by mirrors, bots and caches. ([PyPA guide](https://packaging.python.org/guides/analyzing-pypi-package-downloads/)) | SQL → table of library momentum | Daily data; query monthly |
| **pypistats.org API** | Per-package recent and daily series, 180-day history | Rate-limited per IP; cache daily. **Not for bulk history** (use BigQuery for that). ([API](https://pypistats.org/api)) | JSON | Daily |
| **Adzuna API** | Job ads and salary data | Free keys are for evaluation. Commercial use gets a 14-day trial, then needs a **licence**. Attribution logo required. Aggregates during the trial need written consent. ([ToS](https://developer.adzuna.com/docs/terms_of_service)) | REST | Paid only, if used |
| **USAJOBS API** | US federal job postings | Public data may be copied, stored and adapted for commercial use. API credentials required. Attribution encouraged. ([ToS](https://developer.usajobs.gov/guides/terms-of-service)) | REST | Weekly |
| **HN "Who is hiring" (HF dataset)** | Monthly top-level job comments since 2011 | Dataset compilation is **MIT** ([HF card](https://huggingface.co/datasets/brusic/hacker-news-who-is-hiring-posts/blob/main/README.md)). The comments are third-party text, so store **skill counts only**. | Parquet | Monthly |
| **Google Trends API (alpha)** | Consistently scaled search interest, rolling 5 years | Alpha by application only ([Google](https://developers.google.com/search/apis/trends)) | Apply | — |
| **Stack Overflow question counts** | Monthly question counts. New questions fell from 207k/month (2014) to under 1k (Sep–Oct 2026). | **CC BY-SA 4.0** aggregates ([datahub](https://datahub.io/core/stack-overflow-questions)) | CSV | Monthly |
| **LinkedIn / Glassdoor** | — | Glassdoor bars scraping and commercial use without written consent ([summary of ToS](https://conductatlas.com/platform/glassdoor/glassdoor-terms-of-use/prohibition-on-scraping-and-commercial-use/)). LinkedIn's help page couldn't be fetched, but LinkedIn says publicly that it won its scraping case against hiQ ([LinkedIn news](https://news.linkedin.com/2022/november/court-order-affirms-linkedin-s-legal-positions-against-hiq-in-da)). **Do not scrape.** | — | — |

---

## 3. Interview-question sources

**Reusable (licence verified):**
- `satwikkansal/wtfpython`: **WTFPL**, about 36k stars. It's the best seed for "twisted" questions. ([ecosyste.ms](https://repos.ecosyste.ms/hosts/GitHub/repositories/satwikkansal%2Fwtfpython))
- `yangshun/tech-interview-handbook`: **MIT**. General interview process and DSA. ([ecosyste.ms](https://repos.ecosyste.ms/hosts/GitHub/repositories/yangshun%2Ftech-interview-handbook))
- `jwasham/coding-interview-university`: **CC BY-SA 4.0**. A CS study-plan taxonomy. Share-alike applies to derived text. ([ecosyste.ms](https://repos.ecosyste.ms/hosts/GitHub/repositories/jwasham%2Fcoding-interview-university))
- `TheAlgorithms/Python`: **MIT**. Algorithm implementations to use as reference solutions. ([ecosyste.ms](https://repos.ecosyste.ms/hosts/GitHub/repositories/TheAlgorithms%2FPython))
- `exercism/python` (**MIT**) and `exercism/problem-specifications` (**MIT**). The latter gives `canonical-data.json` with test inputs and expected outputs, ready-made auto-graders. ([python](https://www.Github.com/exercism/python), [specs](https://github.com/exercism/x-common))
- Python's official **Programming FAQ**: about 67 Q&As that already *are* the classic trick questions (UnboundLocalError, lambdas in a loop, shared defaults, aliasing in `y = x`, `-22 // 10`, `a_tuple[i] += [...]`, `is` vs `==`, name mangling). Licensed under the PSF licence. ([FAQ](https://docs.python.org/3/faq/programming.html), [licence](https://docs.python.org/3/license.html))

**Not reusable:**
- Popular "python-interview-questions" repos with **no licence**: `sigmavirus24` ([ecosyste.ms](https://awesome.ecosyste.ms/api/v1/projects/github.com%2Fsigmavirus24%2Fpython-interview-questions)), `Devinterview-io` ([ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2FDevinterview-io%2Fpython-interview-questions)), `learning-zone` ([GitHub](https://github.com/learning-zone/python-interview-questions)). With no licence, the default is all rights reserved.
- **LeetCode** says content is "our sole and exclusive property" and that crawling or scraping is "strictly forbidden". ([terms](https://leetcode.com/terms))
- **GeeksforGeeks**: content created for GFG is GFG's exclusive property, with reproduction and redistribution barred. ([user policy](https://www.geeksforgeeks.org/user-policy/))
- **InterviewBit/Scaler** bars copying content and any automated system (§7, §10). ([terms](https://www.interviewbit.com/pages/terms/))
- **Glassdoor**: see §2.
- **Project Euler** is CC BY-NC-SA 4.0, so non-commercial use only. ([copyright](https://projecteuler.net/copyright))

**Recommended approach:**
1. Build the topic taxonomy from §6, which comes from the official docs.
2. Have an LLM write **original** questions for each topic in 6 formats: concept, predict-output, spot-the-bug, Parsons, write-code, and review-AI-code.
3. For each question, generate **twisted variants**:
   - same concept, new surface: renamed variables, different data, an irrelevant clause added;
   - negation: "which is NOT…";
   - trap versions: mutable default, late-binding closure, `is` on small ints, `+=` on a tuple's list, `-x // y`, shallow copy, the class-vs-instance attribute trap.

   Why variants matter: in the GSM-Symbolic study, LLMs lost up to 65 % accuracy when one irrelevant clause was added, a sign of pattern-matching rather than reasoning. ([arXiv 2410.05229](https://arxiv.org/html/2410.05229v2)) It's reasonable to expect the same of learners who memorise one wording, which is why each concept needs several surface forms. This is an inference and has not been tested on learners.
4. Use wtfpython and the official FAQ as the **seed list of traps**, then rewrite them in your own words. The Hitchhiker's Guide "Common Gotchas" page is **CC BY-NC-SA 3.0**, so use it as a reference only. ([gotchas](https://docs.python-guide.org/writing/gotchas/))

---

## 4. Study-material sources (licence checked)

| Source | Licence | Use |
|---|---|---|
| Python docs: tutorial, reference, library, FAQ | Text under **PSF License v2**. Code examples dual-licensed **PSF + Zero-Clause BSD** since 3.8.6. ([license page](https://docs.python.org/3/license.html)) | Can adapt. Keep the PSF notice. Code can be reused freely. |
| PEPs | **Public domain or CC0**, whichever is more permissive ([PEP 1](https://peps.python.org/1)) | Free to adapt |
| A Byte of Python | **CC BY-SA 4.0**, commercial use OK. Code under BSD-3. Attribution with a link is required. ([site](https://cs.du.edu/~intropython/byte-of-python/)) | Can adapt (share-alike) |
| trekhleb/learn-python | **MIT** ([ecosyste.ms](https://repos.ecosyste.ms/hosts/GitHub/repositories/trekhleb%2Flearn-python)) | Code examples |
| Exercism Python track | **MIT** (above) | Exercises and tests |
| Python for Everybody | **Conflicting:** py4e.com says CC BY 4.0 ([py4e](https://www.py4e.com/book)), LibreTexts lists CC BY-NC-SA 4.0 ([LibreTexts](https://eng.libretexts.org/Bookshelves/Computer_Science/Programming_Languages/Python_for_Everybody_4e_(Severance)/zz%3A_Back_Matter/30%3A_Detailed_Licensing)) | Treat as NC until clarified |
| Think Python 3e | **CC BY-NC-SA 4.0** ([Green Tea Press](https://greenteapress.com/wp/think-python-3rd-edition/)) | Reference only if commercial |
| Automate the Boring Stuff 3e | **CC BY-NC-SA 3.0** ([site](https://automatetheboringstuff.com/)) | Reference only if commercial |
| CS50 (incl. CS50P) | **CC BY-NC-SA 4.0** ([CS50 licence](https://cs50.harvard.edu/x/2025/license/)). CS50P weeks: functions, conditionals, loops, exceptions, libraries, unit tests, file I/O, regex, OOP, et cetera ([CS50P](https://cs50.harvard.edu/python)) | Use as a syllabus cross-check |
| OpenStax *Introduction to Python Programming* | **CC BY-NC-SA 4.0** ([preface](https://openstax.org/books/introduction-python-programming/pages/preface)) | Reference only if commercial |
| Stack Exchange dump | Historically CC BY-SA 4.0. Since 2024 the official download needs a login and a promise not to train LLMs on it. ([heise](https://heise.de/-9823083)) | Use only for "what confuses people" tag counts |

**Rule:** if LogicForge will ever charge, treat every NC source as a *coverage checklist*, not as text to copy, and generate original explanations instead.

---

## 5. Import pipeline

**Schema (Postgres):**
```
topic(id, parent_id, slug, title, level[0-5: basics→interview→mastery],
      doc_anchor_url, prereq_ids[], est_minutes_brief, est_minutes_deep,
      high_yield bool, trend_score float, interview_score float)
item(id, topic_id, kind[concept|predict|bug|parsons|write|review_ai|flash],
     variant_of_id, twist_type[null|rename|noise|negation|trap|edge],
     difficulty 1-5, body_md, starter_code, reference_solution, tests_json,
     hints[], solution_md, source_id, licence, attribution, origin[original|adapted|imported],
     content_hash, embedding vector, status[draft|auto_ok|human_ok|retired], created_at)
source(id, name, url, licence, commercial_ok bool, share_alike bool, retrieved_at)
signal(topic_id, kind[so_survey|jb_survey|pypi|hn_jobs|user_report|faq_presence], value, period, source_id)
fsrs_card(user_id, item_id, stability, difficulty, due, state, last_review)
```

**Steps:**
1. **Taxonomy:** parse the tutorial, reference and library tables of contents into `topic` rows with `doc_anchor_url`.
2. **Import permissive sources:** wtfpython, the FAQ, Exercism canonical data, TheAlgorithms. Store `licence` and `attribution` per row, and block NC sources with `commercial_ok=false`.
3. **Generate:** an LLM writes original items per topic and kind, plus 3–5 twist variants.
4. **Verify automatically:** run `reference_solution` against `tests_json` in a sandbox. For predict-output items, *execute* the snippet and compare with the stated answer. For bug items, confirm the buggy code fails a test and the fix passes it. Add ruff and mypy lint.
5. **Dedupe:** use `content_hash` for exact duplicates. For near-duplicates, flag cosine similarity above about 0.92 on embeddings, except between twist siblings, which are meant to be similar.
6. **Review:** a human spot-checks a sample (for example 10 %) and every item flagged by an LLM-as-judge for ambiguity or a wrong answer.
7. **Interview-frequency signal, without forbidden scraping:** `interview_score` = a weighted mix of:
   - the topic's presence in the official FAQ, wtfpython and tech-interview-handbook;
   - library usage from the surveys;
   - PyPI momentum;
   - skill mentions in HN hiring posts;
   - **user reports** ("I was asked this", with company type and date), which will become the strongest signal over time.
8. **Refresh cadence:**
   - **Yearly:** surveys and Octoverse.
   - **Monthly:** PyPI and HN counts.
   - **Each Python release (October):** re-diff the doc tables of contents for new topics. The docs are now on 3.15, which includes items such as `annotationlib`, `compression.zstd` and `concurrent.interpreters`.
   - **Continuously:** user reports.

---

## 6. Complete Python checklist (zero → mastery)

Built from the tutorial ([TOC](https://docs.python.org/3/tutorial/index.html)), the language reference ([TOC](https://docs.python.org/3/reference/index.html)), the library reference ([TOC](https://docs.python.org/3/library/index.html)) and the FAQ.

**L0 Setup:** interpreter, REPL, scripts and arguments, source encoding, venv and pip, editor and debugger.

**L1 Basics:**
- numbers (int, float, `//`, `%`, negative floor division)
- strings (slicing, immutability, f-strings, `format`, raw strings, Unicode)
- lists, `if`/`for`/`while`, `range`, `break`/`continue`, loop-`else`, `pass`
- input/output, comments, PEP 8 style

**L2 Data structures:** list methods, stacks and queues, comprehensions (including nested), unpacking, `del`, tuples, sets, dicts, looping techniques, sequence comparison, shallow vs deep copy, aliasing.

**L3 Functions:**
- defaults (the mutable-default trap), keyword arguments, positional-only `/` and keyword-only `*`
- `*args`/`**kwargs`, unpacking, lambdas, docstrings, annotations
- scope (LEGB, `global`/`nonlocal`, UnboundLocalError), closures (late binding)
- higher-order functions, decorators, recursion

**L4 Errors and files:**
- exceptions, `try`/`except`/`else`/`finally`, `raise`, chaining, custom exceptions, `ExceptionGroup`/`except*`, notes
- context managers and `with`
- file modes, `pathlib`, `json`, `csv`

**L5 Modules and packages:** import system, search path, `__main__`, packages, relative imports, `__init__`, circular imports, `.pyc`, reload pitfalls.

**L6 OOP:**
- classes and instances, class vs instance variables, methods, `self`
- inheritance, MRO, `super()`, multiple inheritance, name mangling
- `@classmethod`/`@staticmethod`, `@property`, special methods (data model), `__eq__`/`__hash__`
- dataclasses, `enum`, ABCs, protocols, `__slots__`, `__del__` caveats

**L7 Iteration:** the iterator protocol, generators, `yield from`, generator expressions, `itertools`, `functools` (partial, lru_cache, reduce, singledispatch), `operator`.

**L8 Standard library core:** `collections` (deque, Counter, defaultdict, namedtuple), `heapq`, `bisect`, `datetime`/`zoneinfo`, `re`, `math`/`decimal`/`fractions`/`random`/`statistics`, `os`/`sys`/`shutil`/`subprocess`, `argparse`, `logging`, `copy`, `pprint`, `textwrap`, `hashlib`/`secrets`, `sqlite3`, `pickle`, `tomllib`, `zipfile`.

**L9 Typing and quality:** `typing` (generics, TypeVar and the new type-parameter syntax, Protocol, TypedDict, Literal, overload), the `type` statement, annotations semantics; `unittest`, `pytest`, `doctest`, `mock`; the debugger and profilers (`pdb`, `timeit`, `cProfile`, `tracemalloc`).

**L10 Concurrency:** GIL and free-threading, `threading`, `multiprocessing`, `concurrent.futures`, `asyncio` (coroutines, tasks, `await`, `async with`/`for`), `queue`, `contextvars`, subinterpreters.

**L11 Internals and mastery:**
- data model and the type hierarchy, descriptors, metaclasses, `__init_subclass__`, `__class_getitem__`
- `match` statement (patterns), walrus `:=`, evaluation order and precedence
- memory (refcounting, `gc`, `weakref`), identity (`is`, small-int and string interning, `id` reuse)
- floating-point representation error, `dis`/`ast`/`inspect`, the import machinery (`importlib`), C extensions/`ctypes`

**L12 Ecosystem (trend-weighted):** packaging (pyproject, uv), FastAPI/Django/Flask, Pydantic, pandas/NumPy/Polars, scikit-learn/PyTorch, requests/httpx, BeautifulSoup, ruff/mypy, LLM SDKs.

---

## Recommended plan

1. **Make the official docs the backbone.** They're PSF/0BSD-licensed and permissive. Build the §6 taxonomy from them so coverage is complete and every topic links to its docs anchor.
2. **Write original text by default.** Import only permissively licensed sources (MIT, WTFPL, CC0, PSF, CC BY(-SA)). Keep NC books (Think Python, ATBS, CS50, OpenStax) as coverage checklists only.
3. **Give every topic two depths:** a brief track (one key idea, one trap, 3 retrieval items) and a deep track (worked example → faded example → Parsons → write → review-AI-code). The time budget picks the track.
4. **Schedule with py-fsrs.** For a 3-day budget, cap intervals at the deadline, use hour-scale gaps and show high-yield topics only. For 3 months, use FSRS defaults and full coverage.
5. **Gate every generated item on execution:** reference solution passes the tests, predict-output answers are executed, and bug items fail before the fix and pass after it. Add an LLM-as-judge pass and human spot-checks.
6. **Give each concept 3–5 twisted variants** seeded from wtfpython and the official FAQ, so learners recognise the concept in any wording.
7. **Compute trends from licensed aggregates only:** SO survey (ODbL), PyPI BigQuery (CC BY), HN counts, USAJOBS, plus user "asked in interview" reports. Never scrape LeetCode, GfG, InterviewBit, Glassdoor or LinkedIn. Adzuna needs a paid licence if used.
8. **Refresh** surveys yearly, downloads and jobs monthly, the docs table-of-contents diff each October release, and user reports continuously.
