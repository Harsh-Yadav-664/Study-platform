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
src/server/actions/   server actions (session check, Zod, rate limit)
src/server/views.ts   data for pages, read on the server
src/server/content/   what the browser may see of an item
src/content/          skills and items (src/content/skills/*.ts), roadmap JSON (src/content/roadmap/), tracks (src/content/tracks.ts)
content-src/          roadmap source in Python, one folder per track (roadmaps/<track>/s*.py); build.py runs every predict check
drizzle/              migrations
tests/                vitest unit tests
scripts/e2e/          end-to-end check against a running local demo

## Security rules (never break)
- Secrets only in server code and env vars. Never prefix a secret with NEXT_PUBLIC_.
- Never accept API keys or URLs from the client.
- Hidden tests and reference solutions are never sent to the browser.
- Every API route: check the session, validate input with Zod, rate-limit AI and judge calls.
- Pyodide runs are terminated after 5 seconds.
- Grading results come only from the server.
- Learning state (attempts, mastery, reviews) lives in Postgres only, never localStorage.
- Never run user code on a public app server. Graded runs go through Judge0 (src/server/judge/) when JUDGE0_URL is set.
  The only exception is local mode (LOGICFORGE_LOCAL_JUDGE=1): a Pyodide sandbox in a worker thread with no env, a 5 s kill,
  host modules blocked, and only for requests to localhost. It is off on Vercel or when LOGICFORGE_PUBLIC=1.
  With neither, code grading returns "unavailable".
- The skill map (per-skill mastery) drives lessons. Never use a single level as the main logic.

## AI coach rules
- All prompts live in src/server/coach/prompts.ts.
- The coach never writes a solution. Hint levels: nudge, concept, pseudocode, partial code.
- The learner may reveal the stored answer on any practice item ("Show the answer"). It is logged as
  solution seen, so that attempt counts as assisted. Never on solo checks or in the interview room.
- Log model, tokens_in, tokens_out and cost for every call.
- AI is called only on the triggers in the spec, never on every keystroke.

## Code rules
- No `any`. Small functions. Pure logic in src/server/learner is unit-tested.
- DB changes only through Drizzle migrations.
- Every feature: Vitest tests for logic, one Playwright test for the main flow.
- Content files must pass `npm run content:validate`.
- Roadmap content is edited in content-src/roadmaps/<track>/*.py, never in the built JSON. Run `npm run roadmap:build`.
  `LF_TRACKS=python,ai-ml` limits the build to those tracks. A new track: add it to src/content/tracks.ts, then import its JSON in src/content/roadmap/index.ts. Never commit placeholder roadmap JSON.
- Job descriptions pasted on /plan/job are read once with the keyword list in src/lib/jd.ts. Never store, log or send that text to an AI model.
  Original wording only; see docs/CONTENT-PLAN.md for which sources may be imported and under what licence.
- Coding problems live in content-src/problems/pNN_*.py (helper plib.py, rules in docs/PROBLEMS.md). Every statement, example and test is our own writing: never copy text, examples or tests from LeetCode, Codeforces or any other site, and never claim a company asked a problem. Run `npm run problems:build` after editing; it writes src/content/problems/.
- Diagrams and videos for topics live in content-src/roadmaps/<track>/media.py, stage files or videos.py (helpers in roadmaps/mediakit.py). Videos: YouTube embeds only (official player, privacy-enhanced), never downloaded or re-hosted; check every id with YouTube's oEmbed first (an error means embedding is off: drop it); set start/end in roadmaps/clips.py from the creator's chapters or the transcript, not by guessing. Videos stay free to watch even on paid plans (see docs/VIDEOS.md).
- One PR per task, conventional commit messages, update docs/CHANGELOG.md.
- Do not rewrite or delete files outside the task.

## Commands
npm run demo | dev | lint | typecheck | test | e2e | db:generate | db:migrate | content:validate | roadmap:build | build

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->
