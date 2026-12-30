# Changelog

## 2026-12-30 (v13, teaching that sticks)

Research and design: docs/TEACHING.md.

- **Explain it another way:** after the notes, "Did that click?" On "Partly" or "Not really", pick the part that lost you and a way to hear it (simpler words, an everyday picture, step by step, a real use, the common mix-up, back to basics). AI explanations are grounded in the topic's notes and never repeat an angle already tried; without AI, a built-in explanation is assembled from the topic's reviewed content. Each one asks "Did this one click?" and follows with one quick question. After two misses, the topics it builds on are linked.
- **Learns how you learn:** what clicks is saved; the way that has worked for you is picked first and named, and the practice coach explains that way too. The coach now explains the idea for real when you say you don't get it (rule 6b).
- **Teach it back:** explain the topic in your own words. With AI it's marked against the topic's points, with the one gap to fix first and a button to explain any missing point; without AI, a self-check list.
- **Guess first:** one question before the notes on a new topic (doesn't count as a miss).
- **How sure?** on quick-check questions; sure-but-wrong is flagged.
- **Shaky topics come back sooner:** needing a re-explanation, a weak teach-back or a sure-but-wrong answer brings the next recall one step earlier, until a good recall.
- **Real-life use for all 574 topics:** "Where you'll use this" and a 10-20 minute "Try it for real" task on every topic page (content-src/uses/, `npm run uses:build`). English only for now.
- Database: migration 0007 adds `explain_events`, `teachbacks`, `attempts.confidence` and `topic_progress.shaky`.

## 2026-12-25 (v12, coding problems and a simpler home page)

- **Problem bank:** 202 original coding problems (57 easy, 110 medium, 35 hard; 162 interview style, 40 contest style) at /problems. Each has its own statement and tests, starters in Python, C++ and Java, 2 to 4 hints, an explained approach and reference solutions. Sources: content-src/problems/ (see docs/PROBLEMS.md); `npm run problems:build` checks that all three solutions agree on every test and that the starters compile.
- **Grading:** Run (shown examples), Submit (every hidden test, stops at the first failure, shows small failing tests), and Try your own input. Local demo: python3/g++/javac on 127.0.0.1; production: Judge0 (Python id 71, C++ 54, Java 62). Results saved in the new problem_submissions table; a solve after opening hints or the solution counts as solved with help.
- **Simpler home page:** hero says what LogicForge is, four pillars (Learn, Practise, Prove, Plan), the six subjects, the problem bank as the part to try first, the hint ladder, then one compact list of every feature. Seven long feature sections removed.
- **Findable pages:** public /topics/<id> pages (short notes, what each topic covers, problems that practise it) for all 574 topics, public problem pages, both in the sitemap. Syllabus topics link to them; in-app topic pages list their problems.
- Issues filed: weekly and monthly leaderboard (#32), paid plan contents (#33), share cards (#34), reminders and weekly email (#35).

## 2026-12-25 (v11, every subject up front)

- **Home page and setup cover all six subjects.** The hero, the page title and the counts are about Python, AI and ML, DSA, C++, Java and competitive coding together. A "Pick a subject" grid sits right under the hero, and each card opens that roadmap in one click, with no account needed. Setup offers the same six buttons. The old "Python first, more on the way" section with stale labels is gone. The header has a Subjects link, and the footer links every syllabus.
- **Focus on any subject.** The subject you focus on is now saved on its own (new table `learner_prefs`, migration 0005), so C++, Java and competitive coding can be the focus too. A new guest who opens a subject from the home page is focused on it. Today, the daily challenge, mock tests, quizzes and the profile follow it. A guest who starts with a roadmap-only subject gets the DSA practice path, so Today works straight away.
- **Job readiness:** SDE intern now weighs the DSA track (any language) most. New roles: C++ developer, Java backend developer, and quant or trading developer.
- **DSA in one language (#27):** pick Python, C++ or Java on any code example's tabs, and DSA quizzes, the daily challenge and topic checks show code only in that language. Questions without code always stay.
- **Platform note (#20):** C++ and Java "what does this print" checks say the output is from GCC on Linux (C++20) or JDK 21, since sizeof or HashMap order can differ elsewhere.
- **Content build (#18):** a Python snippet that runs longer than 10 seconds stops the build with a clear message, on Linux and macOS.
- **CI (#19):** compiled C++/Java check results are cached between runs, so only new or changed snippets are compiled.

## 2026-12-24 (v10, a testable stage)

- **Videos on the new tracks:** 86 YouTube videos on DSA (32), C++ (22), Java (19) and competitive programming (13), 24 of them in Hindi from well-known Hindi teachers. Every id was checked with YouTube's oEmbed (embedding allowed); played in YouTube's own privacy-enhanced player, click to load. Hindi videos come first in Hindi mode and carry an "in Hindi" tag. Rules: docs/VIDEOS.md.
- **Hindi:** the Java track is now fully in Hindi (C++ and DSA already were). Competitive programming stays in English for now; in Hindi mode its roadmap says so and points to "Read in Hindi" (AI translation, when the coach is set up).
- **Translation check:** a single line of source code (an answer option like `while (node) { ... }`) may stay exactly as in English, so translators no longer pad code with Hindi; 14 padded options were put back to plain code.
- Build: a track folder may have `videos.py` (VIDEOS = {topic_id: [video(...)]}); `video(..., lang="hi")` marks a Hindi video.

## 2026-12-22 (v9, features from the competitor research)

Research and sources: docs/COMPETITORS.md.

- **Daily challenge and streak** (`/daily`): three questions a day, one recall from a weak or due topic and two fresh ones from the next topics on your path, drawn once per day (India time). The day counts only if every answer was your own; showing an answer first still teaches but doesn't count. A freeze is earned every 7 days in a row (up to 2) and covers one missed day. Shown on Today, Practice and the profile.
- **Mixed practice**: a new quiz scope with one question per topic and neighbours from different roadmap stages. Reviews now alternate skill paths, and the interview-card drill takes new cards across topics in turn.
- **Timed online-assessment mocks** (`/assess`): "campus OA style" (concepts, output and fill-in, code reading, 2 coding problems; 60 minutes) and "product-company style" (fewer quick questions, 3 harder coding problems; 75 minutes). Each section has its own server-checked timer, there's no help, answers are graded on the server (coding by hidden tests), late answers don't count, and the report shows each section and the areas that lost the most marks. Styles only: no company's real test is copied or named.
- **Certificate exams** (`/certificate`): one per subject, unlocked after half of its core and interview topics, 40 random questions in 45 minutes, pass mark 70% (bands Pass, Merit 80%, Distinction 90%), one attempt a week, an account needed (the certificate carries your name). Passing issues a public verify page (`/verify/<id>`) that shows only the name, subject, band and date, and says it is a LogicForge certificate, not a degree or a government qualification.
- **Tap-a-term glossary**: 303 words with a Hindi meaning, a plain line in English and in Hindi and a tiny example. Lesson text underlines the first use of each word (never inside code; ML words stay out of Python lessons); tap or hover for the note. `/glossary` searches all of them in either language.
- **Code visualiser** (`/visualise`): runs Python under `sys.settrace` in the browser's Pyodide worker (same 5-second kill, 400-step cap) and steps forward and back through each line with every frame's variables, which names share one object, return values and the output. "Visualise my code" on practice exercises opens it with your code (not in solo checks or the interview room).
- **Flashcard export** (`/cards`): a topic's or a subject's interview cards (with their twisted wordings) and memory hooks as an Anki TSV, a CSV, or a page that prints cleanly, in the learner's language.
- **Job readiness** (`/readiness`): a 0-100 score for SDE intern, Python developer, data analyst, ML engineer and GenAI developer from finished topics, their check scores and lesson mastery, with the three things that would raise it most. Also a profile panel.
- New pages are on the home page (features 09-12), the nav (Tests), Practice and Today; the setup page can send a guest back to any of them.
- Search box keeps "Search" readable on narrow phones.
- Privacy draft says what daily challenges, tests and certificate pages store and show.
- Database: migration 0004 adds `streaks`, `daily_challenges`, `exams` and `certificates`; guest progress in them moves with the account.

## Unreleased: C++, Java, DSA and competitive programming tracks

- Roadmaps can now be written in C++ and Java as well as Python. The build compiles and runs every
  C++ (g++ -std=c++20 -O2) and Java (JDK 21 source mode) check in parallel, with a result cache.
  A check can name its own language (`lang="cpp"`) so the DSA track can mix Python, C++ and Java.
- Four new tracks with full outlines (content-src/roadmaps/<track>/OUTLINE.md): C++ (96 topics),
  Java (90), DSA (90, with system design basics) and competitive programming (89, with quant-firm
  puzzles). Stage 0 of each is written; `content-src/roadmaps/outline.py` tracks progress.
- Code examples can be run from the topic page: Python in the browser, C++ and Java on the code judge
  (Judge0 in production; g++/java only in the local demo on 127.0.0.1). Examples in several languages
  show as tabs and remember the learner's pick.
- Job-description plans now recognise C++, Java, Spring, competitive programming, low-latency, quant
  and system design. Roadmap-only tracks can't be "focused" (there is no skill path to enrol in).
- CI installs JDK 21 for the Java checks.

## 2026-12-22 (v8, teaching in Hindi)

- **Lessons teach in Hindi, not just the menus.** Picking हिंदी now serves every roadmap topic (brief, in-depth, covers, memory hook, diagram labels, video notes), every quick check (question, options, explanation), interview cards and their twisted wordings, and the hands-on lessons (idea, analogy, trace notes, prompts, hints, option feedback, approaches, visible test names, model answers) in simple spoken Hindi, with tech words kept in English letters. Code, outputs and answers never change.
- **Stored, not translated on the fly.** Hindi lives in `src/content/i18n/hi/*.json`, each string tied to a hash of its English. Edited English falls back to English until it is translated again. `npm run hindi:status` shows coverage; `npm run content:validate` checks every stored string (code blocks identical, the same inline code, Hindi present, length limits). Workflow and style guide: docs/HINDI.md. The on-demand AI translation button now shows only on topics that still have English left.
- **Explain-it-back answers in Hindi count.** Each rubric word group has Hindi and Roman-Hindi equivalents, and the grader keeps Devanagari.
- **Coach in Hindi.** The AI coach answers in simple Hindi for Hindi readers, and in Hindi/Hinglish for anyone who writes to it that way. The built-in coach, mistake names and questions, and Python error meanings are in Hindi too.
- **Read-aloud in Hindi** uses a hi-IN voice for Hindi text and an English voice for any string still in English; code is mentioned in Hindi, not read out.
- **The whole interface in Hindi:** home page, today, roadmap, topic page, lessons and exercises, reviews, proof, map, mistakes, plans, job-ad planner, interview room, settings, sign-in, errors and server messages. Wording made consistent (topic, plan, practice in English letters instead of mixed transliterations). Legal pages stay English, with a Hindi note saying why.
- Devanagari font (IBM Plex Sans Devanagari) and slightly taller line height in Hindi.

## 2026-12-18 (v7, more questions, sharper search, setup explains itself)

- **916 more checks.** Every Python and AI/ML topic now has 11 or 12 checks (Python 1,251, AI and ML 1,076), so the 5-question mix repeats far less. Most new ones are real-world scenarios, then predict, fill the blank, put in order and concept. Existing check ids are unchanged, so saved progress still lines up.
- **AI coach on Gemini Flash-Lite** uses the cheapest thinking level (`minimal`); other Gemini 3 models use `low`. Prices for `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite` added to the cost log.
- **Search ranks by the rarer word.** In "pandas groupby", the topic titled with groupby now comes first instead of a general pandas topic.
- **Setup explains itself.** A guest who opened the full roadmap and then taps Today, Review, Progress, Interview, Proof, Settings, Mistakes or Map sees why a goal is needed, with a way back to the roadmap, and returns to that tab after saving the goal.
- The setup page and the 5-minute check are now fully in Hindi, with the language and theme switches on the setup page.
- The header search box reads "Search" so it fits on phones.
- Checked in headless Chrome at 1440px and 390/360px, English and Hindi, light and dark: 32 pages plus the full guest flow (goal, 5-minute check, topic check, quiz, job-ad plan). Screens in docs/screens/v7.
- No payments or plan limits were added.

## 2026-12-18 (v6, launch-ready: complete tracks, new question types, dark mode, Hindi, search, quiz, profile, deploy)

- **Python track** now 15 stages, 112 topics, 573 interview questions, 764 checks. New topics: operators, control-flow extras, the four OOP pillars, OOP design, system tools (os, sys, subprocess, argparse), Tkinter GUIs, coding-round data structures, sorting and searching, recursion and DP, and rapid-fire theory.
- **AI and ML track** now 14 stages, 97 topics, 457 interview questions, 644 checks. Starts with "AI, ML, deep learning and generative AI: what's the difference". Added hypothesis testing, special problems (recommenders, time series, anomaly detection, association rules, reinforcement learning), frameworks, vision tasks, generative models, text preprocessing, prompting, fine-tuning and an interview stage (rapid fire, ML system design, explaining your project).
- **Memory hooks.** Every topic has "Picture it" (an everyday image) and "Remember" (one line).
- **New question kinds:** real-world scenario, fill the blank and put the lines in order, next to predict, concept and AI-code review. Fill and order checks are executed at build time like predict checks.
- **Randomness.** Each topic check asks a fresh mix of 5 of its questions, signed by the server so the score can't be faked; options are shuffled per visit. New `/quiz`: a random mix by track and scope (everything, one stage, what you studied, your weak spots), 10 or 20 questions, with the topics to revisit at the end.
- **Profile** at `/profile`: record, next steps, what to revise, last 14 days, strong and weak spots, habits to fix, account. Panels come from a registry in `src/server/profile/panels.ts`, so a new panel is one entry and one component.
- **Search**: Ctrl/⌘K or "/" in the header, typo tolerant, and `/search`.
- **Dark mode** (system, light, dark), including the code editor and diagrams, with no flash on load.
- **Hindi**: the interface (menus, buttons, page guides) in Hindi via the EN / हिं switch; any topic can be AI-translated to Hindi on demand (needs an AI key).
- **Read aloud** on topics and lessons with the device's own voices, reading like a person: code, tables, links and symbols are skipped or said naturally.
- **Page guides**: every tab opens with a short "On this page" box, which can be hidden.
- **AI coach**: one client for Gemini, OpenAI, Groq, Anthropic and any OpenAI-compatible API (`AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`), a per-learner daily limit, cost logged per reply, falls back to the built-in coach. `npm run ai:check` tests the key.
- **Production**: env checks at startup, `/api/health`, robots and sitemap, error and 404 pages, security headers, draft privacy and terms pages, password reset by email when Resend is set up. See docs/DEPLOY.md and docs/LAUNCH-CHECKLIST.md.
- No payments or plan limits were added.

## 2026-12-16 (v5, see the roadmap without the check, features shown big)

- **Full roadmap in one click.** "Open the Python roadmap" on the home page, the syllabus and `/start` makes the visitor a guest on the spot and opens `/roadmap?view=all`. No check and no setup questions. Topic pages work for these guests too. The check's intro also offers "Open the full roadmap instead".
- **My path / Full roadmap switch.** One large two-way switch on the roadmap, on Today and on the check's results replaces the three small cards. With no plan and nothing proven, the roadmap now opens on the full list; "My path" sends someone who hasn't taken the check to it. `?view=mine` and `?view=all` pick a side explicitly.
- **Home page rebuilt around the features.** The hero leads with "Open the Python roadmap" and "Find my level in 5 min". A dark band lists all eight features as large links. Each feature then gets its own section with a large heading, three plain points, a button and a picture of it: the full roadmap, your own path, plans for 3 days to 3 months, plans from a job ad, hints then approaches then the answer, theory with diagrams and videos, AI-code review, and interview practice. The "why people give up" section was folded into these.
- Roadmap page: plan, job ad, interview questions and AI-code review are larger cards (two per row on phones). Plan cards on Today and the check results are larger.
- `roadmapTotals` also counts diagrams and videos. The e2e smoke test checks that a brand-new guest can open the full roadmap and a topic without the check.
- No payments or plan limits were added.

## 2026-12-15 (v4, easier to find, easier to read, Python complete)

- **Home page rebuilt to sell the product.** A playable "What does this print?" question in the hero, the three ways to plan (fitted to you, the full roadmap, from a job ad) each with a small preview, the time-sizing idea, how lessons work, why people quit coding sites and what we do instead, every Python stage linked to the syllabus, the subjects and their status, and short answers to common questions. No pricing yet. A sticky header and a footer link to every public page.
- **Public syllabus** at `/syllabus` (and `?track=ai-ml`): every stage and topic with what it covers, its level and time. Titles and covers only; no answers.
- **Features you can see.** "Plan from a job ad" starts from the home page (`/start?next=/plan/job` runs the two setup questions, then opens the job planner). The check's results, Today (with no plan yet) and the roadmap now show the three ways to plan as cards. Today's side column links every roadmap and practice tool. Practice links the hands-on lessons; Progress links the mistake notebook and roadmap progress.
- **Roadmap page.** The small For me / Everything tabs became three cards (Fitted to me, Everything in order, From a job ad), plus a row of links and a stage jump list. Fixed: the page asked learners who had taken the check to take it.
- **Readability.** Text sizes raised across the app (body 16px, small labels 11.5px or more). Inline code is a light highlight instead of a boxed chip.
- **Lessons.** The guess-first step needs a guess (or "Skip the guess") before moving on. The repeated "Guess before we explain anything." line was removed from 41 prompts. On phones, Theory no longer opens by itself over the question; a line offers it instead. Topic pages fold "What this covers" on phones so the title comes first.
- **Python track completed.** Two new stages and one new topic, 13 topics in all (now 15 stages, 102 topics, 507 interview questions, 384 checks):
  - Coding rounds in Python: built-ins and idioms that save time, common problem patterns, output-prediction traps, bitwise tricks, Python compared with Java, C++ and JavaScript, and solving out loud.
  - Build real things: a command-line to-do app, safe file automation, responsible web scraping, databases with sqlite3 and an ORM, secure Python, and shipping (config, logging, Docker, CI, hosting).
  - What changed in Python 3.11 to 3.14.
- No payments or plan limits were added.

## 2026-12-14 (v3, tracks: Python and AI/ML)

- **Tracks.** Subjects plug into one engine (`src/content/tracks.ts`): Python, AI and ML, DSA in Python. Each roadmap lives in `content-src/roadmaps/<track>/` and builds to `src/content/roadmap/<track>.json`; topic ids are unique across tracks. `/tracks` sets the learner's focus; `/roadmap` and `/plan` switch track with `?track=`. Plans are kept per track (migration `0003_study_plans_per_track`), and Today merges the day's blocks from every plan.
- **AI and ML track.** Roadmap: 11 stages, 76 topics (maths, NumPy, pandas, exploring data, preparing data, classical ML, evaluation, deep learning, transformers, LLM apps, shipping ML), 332 interview questions with twisted rewordings, 270 quick checks run against numpy, pandas and scikit-learn at build time, 23 diagrams and 22 verified YouTube embeds. Six new hand-built practice skills: gradient descent, k-nearest neighbours, decision trees, k-means, a tiny neural network, attention (pure Python, so they run in the browser sandbox).
- **Help in order: hints, then ways to solve it, then the answer.** Hints come one at a time; after the last one the learner can see 2-4 solution approaches (no code) and try again; the answer comes after that. The server enforces the order. After an answer is shown, "Same idea, new problem" offers a fresh transfer item.
- **Short route first, deep route on struggle.** Lessons default to a quick route. Two failed tries on one item, wrong first tries on two items, or a revealed answer offers "Practise this in depth": the full ladder with new "change working code" (modify) and "same idea, new problem" (transfer) items. Every skill has both, and every write item has approaches (555 items in 41 skills).
- **Mistake diagnosis.** The grading harness runs deterministic AST checks when tests fail (for example `max` starting at 0, print instead of return, mutable defaults, off-by-one ranges, changing a list while looping over it, `is` with a literal). Tags feed grading, the coach's Socratic questions and the new mistake notebook at `/mistakes`. AI is still used only on the existing triggers.
- **Job description to plan.** `/plan/job` matches a pasted job description against a fixed keyword list, shows what the learner already covers, what to study and what isn't taught here yet, and builds a "jd" plan with days and minutes. The text is never stored or sent to AI.
- **Navigation.** Today, Roadmap, Practice (reviews, questions, AI-code review, mistakes, interview room), Plan (time plan, job description), Progress (skill map, proof). Old routes still work.
- End-to-end check covers the help order, the quick and deep routes, the AI/ML pages, the job-description flow and track focus. CI installs scikit-learn for the roadmap build.

## 2026-12-14 (v2, lesson screen and media)
- Lessons open on the question. A side panel holds **Theory** (opens by itself only when the step builds on a skill the learner hasn't learned) and **Hints & coach** (opens only when asked, or from "Stuck? Get a hint" after a wrong try). On phones the panel is a bottom sheet.
- Layouts considered: (A) three fixed columns with the coach always visible, the v2 layout, too much at once; (B) coach under the question, which pushed the editor down; (C) question first with one side panel opened on request. C chosen.
- Roadmap topics can carry our own diagrams (boxes and arrows in `content-src/python-roadmap/media.py`, drawn as SVG) and YouTube talks embedded with YouTube's own player in privacy-enhanced mode. Nothing loads from YouTube until play is pressed. `start`/`end` clip a long talk; set them only after watching the part.
- 22 diagrams and 27 talk embeds across 35 topics. Lessons show their topic's diagram on the idea step and in Theory.
- End-to-end check covers the lesson panel, theory for unlearned prerequisites, diagrams and the click-to-load video.

## 2026-12-14 — v2: Python roadmap, time-based plans, answer on request

- Python roadmap: 13 stages, 89 topics from setup to internals and the ecosystem, each with a brief and an in-depth view, a "covers" checklist, 3 or more interview questions with twisted rewordings (450 questions in all), and quick checks (344, including "an AI wrote this" code review). Written in `content-src/python-roadmap/`; the build runs every predict snippet to confirm its answer.
- Time-based plans (`/plan`): goal (basics, interview, mastery), fitted to you or the full roadmap, 1 to 365 days, 15 to 600 minutes a day. Every topic in the goal is always scheduled; time sets the depth (glance, skim, brief, in depth with practice). Rebuilt daily from what's left. Topic recall and question reviews are spaced against the deadline (Cepeda 2008 ratios; FSRS capped at the plan's last day).
- New pages: `/roadmap` (for me / everything), `/roadmap/[topic]`, `/questions` (spaced interview questions, a new wording each time), `/drills/ai-code`. Today shows the day's roadmap blocks and what's due.
- "Show the answer" on every practice item, any time, after a soft "one more hint?" prompt. Logged as solution seen. Still off for solo checks and the interview room. The coach says the choice is the learner's.
- Lessons and topics use a full-height workspace: the steps, the exercise and the coach scroll separately on desktop. The coach, hints and answer moved to the right pane.
- Motion: sliding tab underline, staggered lists, smooth open and close, animated meters; all off with reduced motion.
- Copy: positioned for anyone learning Python, not only people who build with AI; trimmed repeated notes in lessons.
- Migration `0002_roadmap_plans`: `study_plans`, `topic_progress`, `card_reviews`; guest-to-account moves include them.
- `docs/CONTENT-PLAN.md`: learning-science basis, market-trend and interview-question sources with licences, and an import pipeline.

## 2026-12-13 — MVP (`mvp` branch, based on `v2`)

- Runs locally with no keys: embedded Postgres (PGlite) in `.data/`, a generated auth secret, guest sign-in, and a local Pyodide grading sandbox bound to localhost (`npm run demo`).
- Content rebuilt as typed packs in `src/content/`: 35 skills and 401 items across four paths, each skill with a 9-step ladder and two solo checks; a validator runs every reference solution.
- Closed leaks: answers, hidden tests, solutions, rubrics and hints no longer reach the browser; the old API routes are replaced by server actions with session checks, Zod and rate limits.
- New learner engine: placement by binary search (never marks a skill known), Today plan, "prove it" checks, first-try-only mastery updates, FSRS reviews, solved-alone metric, mistake profile, interview room.
- Coach: built-in Socratic coach with no key; optional Gemini, OpenAI or Groq on the server; strips code from replies; off during checks and interviews.
- New notebook-style UI (three directions compared at `/directions`), guest-to-email account linking, settings, sign-in and proof pages.
- Tests: 29 unit tests including real sandbox runs; CI adds the content check and the build; `npm run e2e` drives a full learner flow.

## 2026-12-13 — Phase 1 (`v2` branch): Foundation, Postgres + Drizzle, Better Auth (Google), Sentry & Locked APIs

- Created `v2` branch from `main`, moved build plan to `docs/SPEC.md`, and aligned `AGENTS.md` (Postgres-only learner state, Judge0-only graded execution with `503` stub until Phase 6, per-skill mastery map).
- Moved pure learner logic (`bkt.ts`, `placement.ts`, `reviews.ts`, `skillGraph.ts`) into `src/server/learner/` without rewriting algorithms, and removed all `localStorage` persistence.
- Added Drizzle ORM + Postgres 16-table schema (`src/server/db/schema.ts`), migration scripts (`npm run db:generate`, `npm run db:migrate`), and initial SQL migration (`drizzle/0000_wild_wild_pack.sql`).
- Integrated Better Auth (`src/server/auth/index.ts`, `/api/auth/[...all]`) with Google OAuth support and Sign-In/Sign-Out UI.
- Integrated Sentry (`@sentry/nextjs`), fixed Next 16 `lint` (`eslint .` with `eslint-config-next`), and added GitHub Actions CI (`.github/workflows/ci.yml`).
- Locked `/api/grade` (401 auth + Zod + rate limit + `503` Judge0 stub in `src/server/judge/`), `/api/coach` (401 auth + strict Zod rejecting client keys/URLs/models + server prompt in `src/server/coach/prompts.ts`), `/api/challenge/solution` (401 auth + `solution_seen` Postgres logging), and `/api/learner/state` (401 auth + Postgres persistence).

## 2026-12-12 — Incremental Pedagogy & Engineering Build

- `38aa298` — Initial LogicForge v1: Next.js + Monaco + Pyodide AST Worker + 18 practical Python/AI-ML/Logic challenges + Proving Ground + Solo Readiness Report.
- `6821d9f` — **Chunk 1 (Foundation):** Added Vitest, Zod, `ts-fsrs`, `AGENTS.md` project rules, and automatic 5-second Pyodide execution kill timeout.
- `24699e3` — **Chunk 2 (Learner Engine):** Implemented Bayesian Knowledge Tracing (`bkt.ts`), FSRS spaced review scheduler (`reviews.ts`), adaptive binary-search placement engine (`placement.ts`), and Vitest suite.
- `cfe3b01` — **Chunk 3 (Server Security & Isolation):** Moved full challenges + hidden tests + solutions to server-only `src/server/challenges/`, added Zod-validated rate-limited `/api/grade` & `/api/challenge/solution`, and verified zero client leaks.
- `eccffd2` — **Chunk 4 (Skill Graph & Multi-Rung Content):** Built 16-skill prerequisite graph (`ML` auto-pulls Python prereqs), visual memory diagrams, worked traces, interview facts, Parsons/predict/fix/explain-back/unaided rung items, and 16-question placement bank.
- `eaff5ef` — **Chunk 5 (Placement, Skill Map & Today Plan):** Added adaptive Placement Check UI, `Today: 3 Things` daily plan, and live BKT Skill Map view.
- `b6ba030` — **Chunk 6 (9-Rung Ladder & Coach Upgrades):** Built interactive 9-rung adaptive Skill Ladder (`SkillLadder.tsx`) with 4-level hint ladder, explain-back grading, FSRS scheduling, and Socratic Coach mistake-tag memory.
