# LogicForge

Python that fits you and your time. LogicForge finds what you already know, skips it, and sizes the rest to the days you have, from your first variable to interview questions to how Python works inside. Three days or three months: every topic stays in, only the depth changes. It measures one thing: problems you solved alone.

## Run it on your computer (no keys needed)

Needs Node 22 or newer.

```bash
npm install
npm run demo        # production build, then http://localhost:3000
# or
npm run dev         # hot reload while you edit
```

Everything works offline from keys: a guest account, an embedded Postgres in `.data/`, and a Python sandbox (Pyodide) that only answers requests to `localhost`. Delete `.data/` to start fresh. The browser editor loads Monaco and Pyodide from the jsDelivr CDN, so the first load needs internet.

## What a learner does

1. **Start**: pick a goal (Python foundations, DSA for interviews, Python for ML, intermediate Python), minutes a day and an optional target date. No sign-up.
2. **Skill check**: up to 10 questions, chosen by binary search over the path. "I don't know" is a valid answer. It never marks a skill as known, only as shaky.
3. **Today**: due reviews first, then "prove it" checks for shaky skills, then one new skill, sized to the minutes you set.
4. **Lesson ladder** for each skill: guess first, the idea with an analogy and a step-through trace, predict the output, put lines in order, fix a bug, review AI-written code, write it, explain it in words, then two solo checks.
5. **Help, then the answer if you choose it**: hints come one at a time and the coach asks questions instead of writing code. "Show the answer" is always there on practice items; using it marks that try as assisted. Help is off for solo checks and interviews.
6. **Roadmap**: 15 stages and 102 topics from zero to mastery, including coding rounds and real projects, each with a brief and an in-depth view, a quick check (predict the output, concepts, and "an AI wrote this" code review), and interview questions with twisted rewordings. A large My path / Full roadmap switch sits at the top; anyone can open the full roadmap in one click from the home page, without the check. Plans can also come from a pasted job ad. The public `/syllabus` page lists every topic without signing in.
7. **Plan**: one plan per track: days (3 to 365) and minutes a day. Every topic in the goal is scheduled; less time makes each one briefer, and the plan re-fits to the days left. Recall spacing and question reviews follow the deadline. Today shows every plan you've made, merged.
   **From a job ad** (`/plan/job`): paste a job description to see what you already cover, what to study and what this site doesn't teach yet, then build a plan for it. The text is never stored or sent to an AI.
   **Tracks** (`/tracks`): Python, AI and ML, DSA. Pick a focus; Roadmap and Plan open on it.
8. **Questions**: interview questions on spaced repetition, asked in a different wording each time they return.
9. **Interview room**: 30 minutes, 3 code questions, no help, report at the end.
10. **Proof**: problems solved alone, your mistake patterns, proven skills and interview rounds.

Progress is a guest account until the learner adds an email in Settings; everything moves across.

## How it's built

- Next.js 16 App Router, React 19, TypeScript strict, Tailwind v4.
- Pages read data on the server (`src/server/views.ts`); the browser calls server actions (`src/server/actions/`), each with a session check, Zod validation and a rate limit.
- Drizzle ORM on Postgres (`DATABASE_URL`) or PGlite locally. Better Auth with guest, email and (optional) Google sign-in.
- Content lives in `src/content/skills/*.ts`: 35 skills, 401 items. `npm run content:validate` runs every reference solution against its tests.
- Each track's roadmap (Python, AI/ML) is written in `content-src/roadmaps/<track>/` and built to `src/content/roadmap/<track>.json` with `npm run roadmap:build`, which runs every "predict the output" snippet to confirm its answer. `docs/CONTENT-PLAN.md` covers sources, licences and the import plan for market trends and interview questions.
- The browser only gets a stripped copy of each item (`src/server/content/public.ts`): no answers, hidden tests, solutions, rubrics or hints.
- Code is graded only on the server (`src/server/judge/`): Judge0 when `JUDGE0_URL` is set, the local Pyodide sandbox in local mode, otherwise grading is off.
- Mastery: Bayesian knowledge tracing on first tries only, FSRS spaced reviews (`ts-fsrs`).

## Commands

```bash
npm run demo              # build + start locally with the local sandbox
npm run dev               # dev server with the local sandbox
npm run lint
npm run typecheck
npm run test              # unit tests (includes real sandbox runs)
npm run content:validate  # needs python3 (3.12+) with numpy and pandas; also checks the roadmap JSON is fresh
npm run roadmap:build     # rebuild the roadmap JSON after editing content-src/roadmaps
LF_TRACKS=python npm run roadmap:build  # build only some tracks (comma-separated), e.g. while another is half-written
npm run build
npm run e2e               # with `npm run demo` running: drives a full learner flow over HTTP
npm run db:generate       # after changing src/server/db/schema.ts
npm run db:migrate        # apply migrations to DATABASE_URL
```

## Going to production

See `.env.example`. You need a Postgres database, a `BETTER_AUTH_SECRET`, and a Judge0 server for code grading. An AI key for the coach and Google sign-in are optional. Set `LOGICFORGE_PUBLIC=1` on any public server so the local sandbox can never switch on.
