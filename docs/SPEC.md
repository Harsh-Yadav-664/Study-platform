# LogicForge build plan for Antigravity

Dec 12, 2026 · @Harsh

## In one screen

LogicForge finds out where you actually stand, teaches only what you're missing in small steps, and keeps going until you can solve interview-level questions without help.

1. **Pick a path:** Python, DSA, ML, or interview prep. Java later on the same engine.
2. **Placement check, about 15 minutes:** 10 to 20 mixed questions that get harder or easier as you answer. "I don't know" is a normal answer, not a failure.
3. **Your map:** every topic in the path marked as known, shaky or not learned, so you see where you start and what's left.
4. **Learn one concept at a time:** short explanation, worked example, reorder or fill-in code, write it yourself, explain it back. No videos needed.
5. **Unaided check:** two or three fresh problems with no hints before a topic counts as done.
6. **Review:** finished topics come back days later as quick questions so they stick.
7. **Interview check:** timed, no help, with a "would you pass" report and a gap list.

The AI coach gives hints and asks questions, never full solutions, and remembers the mistakes you keep repeating.

## v2 additions (Dec 14, 2026)

- **Who it's for:** anyone learning Python, from zero, for work or interviews. The edge is that it adapts to what you know and the time you have.
- **Roadmap:** the whole of Python in 15 stages (setup, basics, data structures, functions, errors and files, modules, OOP, iteration, standard library, code quality, concurrency, internals, ecosystem, coding rounds, real projects), tagged core, interview or mastery. Each topic has a brief view (a few minutes) and an in-depth view, a covers checklist, interview questions with rewordings, and a quick check. Linked skills give hands-on ladders.
- **Two ways to follow it:** fitted to you (skims what you've proven) or the full roadmap, the same for everyone.
- **Time plans:** 1 to 365 days and 15 to 600 minutes a day. Every topic in the goal is always in the plan; time decides depth: glance, skim, brief, or in depth plus practice. 15 to 25 % of each day is recall. The plan re-fits to the days left each day.
- **Spacing to the deadline:** first recall the next day, then gaps of about 30 % of the time left for a week-long plan, 15 % for a month, 8 % for longer (Cepeda et al. 2008). Interview questions use FSRS with retention 0.93 and the interval capped at the plan's last day.
- **Interview questions:** each comes back in a different wording, because interviewers rephrase.
- **Content sources:** see `docs/CONTENT-PLAN.md`.
- **Tracks:** subjects are tracks (`src/content/tracks.ts`): Python, AI and ML, and DSA for now. Each roadmap JSON carries its `track`; the loader takes an explicit list, so a new track is one import. Practice skills belong to tracks through their learning paths. The learner's focus track comes from their enrollment path; `/tracks` lists live tracks with progress and sets the focus. `/roadmap` and `/plan` take `?track=` and open on the focus.
- **Plans per track:** `study_plans` is keyed by (user, plan key). The key is a track id, or `jd` for a job-description plan, which stores its own `topic_ids` and `label`. Today merges day 1 of every saved plan; a topic in two plans shows once.
- **Job ad to plan (`/plan/job`):** the learner pastes a job description (up to 12,000 characters). A fixed keyword list (`src/lib/jd.ts`) matches it to areas. Each area resolves to topics by id prefix or title words at runtime, so new tracks are picked up without code changes. The page shows what the learner already covers, what to study, areas asked for that aren't built yet, and things this site doesn't teach (SQL, cloud, Docker and so on). "Build a plan for this job" saves the `jd` plan. The text is read once on the server and never stored, logged or sent to an AI model; the action is rate-limited.
- **Navigation:** Today, Roadmap, Practice (Review, interview questions, AI-code review, mistakes, interview room), Plan (per track and from a job ad), Progress (skill map and proof). Old routes still work. The header shows the focus track quietly, linking to `/tracks`.

## Why people get stuck, and the fix for each

The biggest finding: AI that solves problems for you raises practice scores but not what you can do alone. Every feature below exists to fix one of these problems.

| Problem | What learners and studies show | What LogicForge does |
| --- | --- | --- |
| Can code with AI, freeze without it | 275 students at TU Munich did better on exercises with AI but gained no extra understanding ([TUM, 2026](https://www.edtech.tum.de/?p=3520)). Across 10 studies, AI showed no learning benefit once it was removed from the exam ([meta-analysis](https://arxiv.org/html/2605.04779v1)) | Hints only. Every topic ends with an unaided check, and "solved alone" is tracked separately from "solved with help" |
| Copying solutions hurts later learning | Each earlier question solved with ChatGPT code lowered later grades; asking for explanations helped, asking for solutions hurt ([study](https://arxiv.org/html/2409.09047v1)) | The coach explains and asks questions. Seeing a solution marks the item as assisted and queues a similar fresh problem |
| Tutorial hell | Learners follow tutorials, then can't rebuild the same thing alone; tutorials hide the struggle ([dev.to](https://dev.to/alexhyettdev/why-you-struggle-to-learn-to-code-2ido)) | No video dependency. Every few minutes of reading is followed by doing |
| Freezing on a blank page | Reorder-the-lines (Parsons) problems need less mental load than writing code and helped low-confidence students most ([Hou et al.](https://arxiv.org/html/2311.18115v1)) | A ladder from reading, to predicting output, to reordering, to filling blanks, to writing from scratch |
| Forgetting after a few semesters | Spaced review at the point you'd start forgetting keeps recall high with less work ([FSRS](https://domenic.me/fsrs/)) | Finished topics come back as short review questions on a schedule |
| Not knowing where to start | Too much content with no clear entry point | Placement check plus map; one next step on screen; "Today: 3 things, about 25 minutes" |
| Interviewers ask things you've never heard of | Revision covers only what you happen to remember | Each skill lists commonly asked interview facts, so nothing standard is skipped |
| Learned helplessness | Students paste broken code into an AI with "please fix this" and freeze in interviews on paper ([dev.to](https://dev.to/the_tea_drinker/an-epidemic-of-learned-helplessness-14cc)) | Debugging items teach reading errors; the coach asks what you think is wrong before hinting |
| Not wanting to study any more | Only the hint-only AI tutor raised motivation in the TUM study | Short sessions, visible progress on the map, specific praise ("you nailed loops, dictionaries next"), streaks that forgive missed days |

One more pattern from people who recovered: they turned the AI off for a stretch and rebuilt basics daily ([dev.to](https://dev.to/mahou_anisphia/when-ai-makes-you-forget-how-to-code-5cii)). The unaided check builds that into the product.

## How it works

&#91;embedded content: learner loop · 7 steps\]

The map is the centre: the placement check fills it, each unaided check updates it, and the next gap on it decides what you learn next.

## Placement check

The check finds the edge of what you know in about 15 minutes; it is not a grade.

- **How it picks questions:** it starts in the middle of the path, moves to harder topics after a correct answer and easier ones after a wrong answer or skip, like a binary search over the skill map. It stops when every topic group has a confident label, or at 20 questions.
- **Question types, 1 to 3 minutes each:** predict the output, spot the bug, reorder lines, fill a blank, write a short function, one concept question (for example "what does `is` compare?").
- **Skip button on every question:** "I don't know" counts as evidence, not failure. An optional 3-second self-rating per topic group (never seen, seen it, comfortable) sets the starting point; answers override it.
- **What it records:** correct or not, time taken, attempts, skips, and whether errors were syntax or logic. That separates "forgot the syntax" from "doesn't understand the idea", which need different teaching.
- **Mastery model:** each skill holds a probability that you know it, updated with Bayesian Knowledge Tracing: four numbers per skill (already known, learn rate, guess, slip). A skip or a hint counts as not knowing ([Baker, knowledge inference models](https://learninganalytics.upenn.edu/ryanbaker/ComputationalPsychometricsSanPedro.pdf)).
- **Labels:** not learned below 0.4, shaky from 0.4 to 0.95, known at 0.95 or above. Start with sensible defaults and tune from real data later.
- **Result screen:** the map plus two plain lines, for example "You remember loops and functions but not dictionaries or classes. Start at dictionaries."
- **Keeps updating:** every unaided check moves the map, and you can retake the placement check any time.

## Learning paths and the skill map

All content is one skill graph; a path is an ordered slice of it. Choosing ML without Python pulls the Python skills in automatically, which is exactly the "start ML from Python if you need to" rule.

- **Skill:** one teachable idea (for example "dictionaries" or "sliding window"), with prerequisites, a lesson, at least 8 practice items, 3 unaided-check items and a list of interview-asked facts.
- **Coverage rule:** a path is complete only when every standard interview question for it maps to a skill. Python examples: mutable default arguments, `is` vs `==`, shallow vs deep copy, `*args` and `**kwargs`, generators vs lists, decorators, the GIL, method resolution order.

| Path | Skills in order | Needs |
| --- | --- | --- |
| Python fundamentals | variables and types, input and output, conditions, loops, strings, lists, tuples, dictionaries, sets, functions, scope, errors and exceptions, files, modules | Nothing |
| Python intermediate | comprehensions, OOP basics, inheritance, dunder methods, iterators and generators, decorators, context managers, typing, testing, mutability and copying | Python fundamentals |
| DSA in Python | complexity, arrays and strings, hashing, two pointers, sliding window, stacks and queues, binary search, recursion, linked lists, trees, heaps, graphs, greedy, dynamic programming basics | Python fundamentals |
| ML | NumPy, pandas, plotting, ML maths essentials, data prep, regression and classification with scikit-learn, evaluation and validation, trees and ensembles, clustering, neural network basics with PyTorch, ML interview questions | Python fundamentals |
| Interview prep | timed mixed sets drawn from the paths above, plus a gap report | The path it draws from |
| Java (later) | Same engine, Java content | Nothing |

The 18 challenges in the current repo become items under Python intermediate and ML, including the car showroom build.

## Teaching loop and lesson types

Each skill has two routes. The quick route is the default, because most topics should take about five minutes; the deep route is offered when the learner struggles.

**Quick route (default):** hook, the idea, one predict-the-output item, one AI-review item, one write-it-yourself problem, then the check. A "Know this? Skip to the solo check" link goes straight to the prove page for people who already know the topic.

**Deep route (`/learn/[skill]?route=deep`):**

1. **Hook:** why it matters and how interviews ask it.
2. **Understand the idea:** under 300 words plus one picture of what happens in memory.
3. **See it run:** step through the code line by line with variable values shown.
4. **Predict the output:** two items.
5. **Reorder the lines:** a Parsons item.
6. **Fix the bug.**
7. **Review AI code:** find what's wrong in code an AI wrote.
8. **Change working code:** modify a correct program to do something new.
9. **Write it yourself.**
10. **Same idea, new problem:** a transfer item.
11. **Explain it back:** the AI checks the idea, not the wording.
12. **Unaided check:** two items with no help; this is what moves the map.

Steps whose items aren't written yet are skipped.

**When the deep route is offered:** a calm "Practise this in depth" card appears in the quick route after two failed submits on one item, wrong first tries on two items in the skill, or the answer being revealed. The learner chooses; nothing switches on its own.

**Coach order on practice items:** hints one at a time (a nudging question, a concept reminder, pseudocode, partial code), then "Show ways to solve it" (the item's solution approaches, best first, with their cost), then "Show the answer" behind one soft "I'll try first" prompt. The server enforces the order: approaches are refused until all hints are seen, and the answer is refused until the approaches are seen (or all hints, when an item has no approaches). Each step is logged as an item event, and a revealed answer marks the attempt as assisted. "Ask the coach" stays available at any point. Solo checks, reviews, proofs and the interview room have no help, and approaches are never sent there.

**After a revealed answer:** the next step is the skill's transfer item, "Same idea, new problem", when one exists, so the learner proves the idea on fresh code.

**Code checker (free, no AI):** when tests fail or the code errors, the Python harness reads the code's syntax tree and tags common slips: a max or min started at 0, print instead of return, a missing return, a mutable default, changing a list while looping over it, `is` with a number or string, returning inside the loop too early, `range(len(x) + 1)`, a built-in name reused, a hard-coded answer, and a misnamed function. The tree is read before the learner's code runs. Failing test names add edge-case tags (empty, negative, zero, duplicates, single item). Each tag has a plain label, a Socratic question that never gives the fix, and a skill to practise (`src/lib/diagnosis.ts`). The tags feed the mistake record and the built-in coach.

**Mistake notebook (`/mistakes`):** recurring slips with count, when last seen, a plain explanation, the learner's own code from the last time, and "Fix it", which opens a targeted practice item from the matching skill (`/mistakes/[tag]`).

**When the AI coach runs (the only paid calls):**

- Idle and stuck for 3 minutes, or two failed runs with the same error type.
- You ask for a hint or ask a question.
- Grading an explain-back answer.
- End-of-session summary: "you nailed X, got stuck on Y because Z".

Everything else (the code checker, test results, timers, error translation) runs without AI and costs nothing. The coach always gets your three most frequent mistake tags so it can say "same off-by-one as Tuesday".

**Today screen:** due reviews (about 5 minutes), the next lesson, and one mixed problem from an earlier topic, because mixing topics builds the skill of choosing the right approach.

**Practical builds:** each module ends with a small project (car showroom, inventory, log parser) built in steps against a test suite.

## Architecture and tech stack

&#91;embedded content: system parts · browser, app server, services\]

Keys, hidden tests and grading never reach the browser; the browser only runs practice code for instant feedback.

| Layer | Choice | Why |
| --- | --- | --- |
| App | Next.js App Router, TypeScript strict, Tailwind, shadcn/ui | Already in the repo; one codebase for pages and API |
| Editor | Monaco | Already in the repo |
| Practice runs | Pyodide in a Web Worker, killed after 5 seconds | Free, instant, safe for the user's machine |
| Graded runs | Judge0 CE, self-hosted on a separate VM, latest release, default passwords changed, reachable only from the app server | Python, Java, C++ and JavaScript with hidden tests on the server. Judge0 had sandbox-escape flaws in 2024 ([report](https://cybersecuritynews.com/judge0-security-vulnerabilities/)), so it stays isolated and patched |
| Database | Postgres (managed, such as Neon or Supabase) with Drizzle ORM | Relational data, migrations, scales well |
| Auth | Better Auth or Auth.js, Google and email | Sessions stored in Postgres |
| Validation | Zod on every API input and content file | Bad data fails loudly |
| AI | Vercel AI SDK with one provider interface; cheap Flash-Lite-class model for hints, stronger model for explain-back grading and summaries | Swap providers without rewrites; control cost |
| Rate limits and cache | Upstash Redis | Per-user limits and monthly AI caps |
| Review scheduling | ts-fsrs library; knowledge tracing written in-house (small) | Proven scheduling; BKT is a few dozen lines |
| Background jobs | Inngest | Weekly reports, content checks |
| Monitoring | Sentry for errors, PostHog for product analytics | See what breaks and where learners drop off |
| Tests | Vitest for logic, Playwright for main flows | Lets Claude audit with confidence |
| Hosting | Vercel for the app; a small VM for Judge0 | App scales on its own; the grader scales by adding workers |

## Data model

Thirteen tables cover v1; every learner action is an attempt row, which is what powers the map, the mistake profile and the reports.

| Table | Key fields | Notes |
| --- | --- | --- |
| users | id, name, email, created\_at | Managed by the auth library |
| skills | id, slug, title, track, interview\_facts (JSON) | One teachable idea |
| skill\_edges | from\_skill\_id, to\_skill\_id | Prerequisites |
| paths, path\_skills | path id, slug, title; path\_id, skill\_id, position | A path is an ordered slice of the graph |
| items | id, skill\_id, type (predict, parsons, fill, fix, write, concept, explain), difficulty, content (JSON), is\_check, version | Questions and exercises |
| tests | id, item\_id, input, expected, hidden | Hidden tests are never sent to the browser |
| enrollments | user\_id, path\_id, started\_at, target\_date | Supports "finish Python by Jan 15" style timelines |
| attempts | id, user\_id, item\_id, mode (placement, practice, check, review, interview), code, passed, time\_ms, hints\_used, solution\_seen, error\_tags, created\_at | The main record of learning |
| mastery | user\_id, skill\_id, p\_known, status, updated\_at | Knowledge-tracing state per skill |
| reviews | user\_id, skill\_id, due, stability, difficulty, reps, lapses | Review schedule fields from ts-fsrs |
| mistakes | user\_id, tag, count, last\_seen, example\_attempt\_id | Feeds the coach ("same off-by-one as Tuesday") |
| coach\_messages | id, user\_id, attempt\_id, role, content, model, tokens\_in, tokens\_out | Cost tracking and context |
| study\_plans | user\_id, plan\_key (track id or `jd`), goal, source, days, minutes\_per\_day, label, topic\_ids (JSON), started\_at | One plan per track per learner, plus one job-description plan |

Content files live at `content/<path>/<skill>/lesson.md` and `content/<path>/<skill>/items/*.yaml`, each with a reference solution, and are loaded by `npm run content:seed`.

## Build phases for Antigravity

Build one phase at a time, and hand each finished phase to Claude Code for an audit before the next starts. A phase is done only when every check under it passes.

1. **Foundation:** new repo (or a `v2` branch of Study-platform), Next.js with strict TypeScript, Drizzle and Postgres, auth, Sentry, CI running lint, typecheck and tests.
   - Done when: you can sign in with Google, `npm run db:migrate` works on a fresh database, and CI is green.
2. **Content engine:** skill graph tables, YAML item format with a Zod schema, seed script, and a validator that runs every reference solution against its tests. Port the 18 existing challenges. Write the full Python fundamentals path.
   - Done when: CI fails if any reference solution fails its tests, and every Python fundamentals skill has a lesson, at least 8 items and 3 check items.
3. **Placement check and map:** adaptive question picking, knowledge tracing, skip button, result screen and map.
   - Done when: a new user finishes in 20 questions or fewer and sees every skill labelled known, shaky or not learned; skipping counts as not known.
4. **Lesson player:** the nine-rung ladder, Pyodide runner with the 5-second kill, reorder-lines widget, step-through view, hint ladder, unaided check.
   - Done when: one skill can be learned end to end and its mastery updates in the database.
5. **AI coach:** AI SDK service, the four triggers, mistake tags, rate limits, monthly caps, cost logging.
   - Done when: a set of 30 test prompts never gets a full solution back, every call is logged with tokens and cost, and caps block calls once reached.
6. **Graded runs and interview mode:** Judge0 on its own VM, hidden tests on the server only, timed no-help mode, report.
   - Done when: pass or fail comes only from the server, and no hidden test appears in any page bundle or API response.
7. **Reviews and Today screen:** ts-fsrs queue, daily plan, end-of-session and weekly summaries.
   - Done when: reviews appear on their due dates and Today shows at most three things with time estimates.
8. **More paths:** Python intermediate, DSA in Python, ML (pulling Python prerequisites automatically), then Java.
   - Done when: choosing ML as a new user without Python puts the Python fundamentals skills first on the map.

## AGENTS.md for the repo

Save this doc as `docs/SPEC.md` (export it as Markdown) and the block below as `AGENTS.md` in the repo root, then tell Antigravity: "Read AGENTS.md and docs/SPEC.md, then build phase 1 only."

```markdown
# AGENTS.md

## Source of truth
- docs/SPEC.md defines the product, data model and build phases.
- Build ONE phase at a time. Do not start the next phase until every "Done when" check of the current phase passes.
- If the spec is unclear, add `TODO(question): ...` in code and list it in the PR. Do not guess.

## Stack (do not change without asking)
Next.js App Router, TypeScript strict, Tailwind, shadcn/ui, Monaco, Pyodide (Web Worker),
Drizzle ORM + Postgres, Better Auth (or Auth.js), Zod, Vercel AI SDK, Upstash Redis,
ts-fsrs, Inngest, Judge0 CE (separate VM), Sentry, PostHog, Vitest, Playwright.
Any other dependency: explain why in the PR.

## Folder layout
src/app/              routes and pages only, no business logic
src/server/db/        drizzle schema, queries
src/server/auth/      auth setup
src/server/learner/   placement, knowledge tracing, reviews, Today plan
src/server/coach/     AI triggers, prompts.ts, cost logging
src/server/judge/     Judge0 client
src/components/       UI components
src/lib/              shared pure helpers
content/<path>/<skill>/lesson.md, items/*.yaml
drizzle/              migrations
tests/                vitest unit tests, e2e/ for playwright

## Security rules (never break)
- Secrets only in server code and env vars. Never prefix a secret with NEXT_PUBLIC_.
- Never accept API keys or URLs from the client.
- Hidden tests and reference solutions are never sent to the browser.
- Every API route: check the session, validate input with Zod, rate-limit AI and judge calls.
- Pyodide runs are terminated after 5 seconds.
- Grading results come only from the server.

## AI coach rules
- All prompts live in src/server/coach/prompts.ts.
- Never return a full solution. Hint levels: nudge, concept, pseudocode, partial code.
- Log model, tokens_in, tokens_out and cost for every call.
- AI is called only on the triggers in the spec, never on every keystroke.

## Code rules
- No `any`. Small functions. Pure logic in src/server/learner is unit-tested.
- DB changes only through Drizzle migrations.
- Every feature: Vitest tests for logic, one Playwright test for the main flow.
- Content files must pass `npm run content:validate`.
- One PR per task, conventional commit messages, update docs/CHANGELOG.md.
- Do not rewrite or delete files outside the task.

## Commands
npm run dev | lint | typecheck | test | test:e2e | db:generate | db:migrate | content:validate | content:seed
```

## Sources

- [TU Munich: performance vs learning with AI in programming courses](https://www.edtech.tum.de/?p=3520)
- [Meta-analysis of generative AI on productivity and learning in programming](https://arxiv.org/html/2605.04779v1)
- [How students' ChatGPT use affects their learning](https://arxiv.org/html/2409.09047v1)
- [Hou, Ericson and Wang: Parsons problems](https://arxiv.org/html/2311.18115v1)
- [Why you struggle to learn to code (dev.to)](https://dev.to/alexhyettdev/why-you-struggle-to-learn-to-code-2ido)
- [When AI makes you forget how to code (dev.to)](https://dev.to/mahou_anisphia/when-ai-makes-you-forget-how-to-code-5cii)
- [An epidemic of learned helplessness (dev.to)](https://dev.to/the_tea_drinker/an-epidemic-of-learned-helplessness-14cc)
- [FSRS spaced repetition explained](https://domenic.me/fsrs/)
- [Baker: knowledge inference models in adaptive learning](https://learninganalytics.upenn.edu/ryanbaker/ComputationalPsychometricsSanPedro.pdf)
- [Judge0 security vulnerabilities report](https://cybersecuritynews.com/judge0-security-vulnerabilities/)
- Market and repo findings: the earlier AI coding tutor research doc
