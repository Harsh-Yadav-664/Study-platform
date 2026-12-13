# Changelog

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
