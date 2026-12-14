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
- Learning state (attempts, mastery, reviews) lives in Postgres only, never localStorage.
- Never run user code on the app server. Graded runs go only through Judge0 (src/server/judge/); until Judge0 exists, /api/grade returns 503.
- The skill map (per-skill mastery) drives lessons. Never use a single level as the main logic.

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
