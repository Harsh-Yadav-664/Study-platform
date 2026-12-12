<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->

## LogicForge Project Rules

- `LogicForge build plan for Antigravity.md` defines the core learning science (Placement check, Bayesian Knowledge Tracing skill map, 9-rung ladder from reading/Parsons to unaided checks, FSRS spaced review, 4-level hint ladder, hidden-test isolation, and 5s Pyodide kill).
- Keep the platform zero-config runnable locally (`npm run dev` with built-in local storage + AST Watchdog), while isolating hidden check tests & reference solutions behind server routes (`/api/...`) when grading/checking.
- Commit and push each logical feature chunk separately with clear commit messages; verify `npm run typecheck`, `npm run test`, and `npm run build` before pushing.
- Pyodide practice runs must enforce the 5-second execution timeout (`EXECUTION_TIMEOUT_MS = 5000`).
- Coach prompts must stay strictly Socratic (never reveal complete solutions; hint ladder only).

