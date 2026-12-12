# Changelog

## 2026-12-12 — Incremental Pedagogy & Engineering Build

- `38aa298` — Initial LogicForge v1: Next.js + Monaco + Pyodide AST Worker + 18 practical Python/AI-ML/Logic challenges + Proving Ground + Solo Readiness Report.
- `6821d9f` — **Chunk 1 (Foundation):** Added Vitest, Zod, `ts-fsrs`, `AGENTS.md` project rules, and automatic 5-second Pyodide execution kill timeout.
- `24699e3` — **Chunk 2 (Learner Engine):** Implemented Bayesian Knowledge Tracing (`bkt.ts`), FSRS spaced review scheduler (`reviews.ts`), adaptive binary-search placement engine (`placement.ts`), and Vitest suite.
- `cfe3b01` — **Chunk 3 (Server Security & Isolation):** Moved full challenges + hidden tests + solutions to server-only `src/server/challenges/`, added Zod-validated rate-limited `/api/grade` & `/api/challenge/solution`, and verified zero client leaks.
- `eccffd2` — **Chunk 4 (Skill Graph & Multi-Rung Content):** Built 16-skill prerequisite graph (`ML` auto-pulls Python prereqs), visual memory diagrams, worked traces, interview facts, Parsons/predict/fix/explain-back/unaided rung items, and 16-question placement bank.
- `eaff5ef` — **Chunk 5 (Placement, Skill Map & Today Plan):** Added adaptive Placement Check UI, `Today: 3 Things` daily plan, and live BKT Skill Map view.
- `b6ba030` — **Chunk 6 (9-Rung Ladder & Coach Upgrades):** Built interactive 9-rung adaptive Skill Ladder (`SkillLadder.tsx`) with 4-level hint ladder, explain-back grading, FSRS scheduling, and Socratic Coach mistake-tag memory.
