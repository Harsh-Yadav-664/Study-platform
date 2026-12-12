# LogicForge — Adaptive Python, AI/ML Engineering & Solo Skill Proving Ground

> **Break the AI coding crutch.** Find out exactly where you stand with a 10-minute adaptive placement check, master concepts step-by-step on a 9-rung ladder (never freezing on a blank page), keep recall sharp with FSRS spaced repetition, and prove solo job readiness in a hidden-test Proving Ground.

## Core Learning Loop

1. **Adaptive Placement Check** ([PlacementCheck.tsx](src/components/PlacementCheck.tsx), [placement.ts](src/lib/placement.ts))
   - Binary-searches across your path's prerequisite skill graph (`"I don't know"` skips count as evidence, not failure).
   - Separates syntax recall misses from logic gaps and labels every skill via **Bayesian Knowledge Tracing (BKT)**: `Known` ($\ge 0.95$), `Shaky` ($0.40\text{–}0.94$), or `Not Learned` ($< 0.40$).
2. **Prerequisite Skill Map & "Today: 3 Things" Plan** ([SkillMapView.tsx](src/components/SkillMapView.tsx), [skillGraph.ts](src/lib/skillGraph.ts))
   - Selecting **AI / ML Engineer Python** automatically pulls in unmastered Python fundamentals first.
   - Generates a focused ~25-minute daily plan: **Due FSRS Review** + **Next Skill Ladder** + **Mixed Recall Drill**.
3. **9-Rung Adaptive Skill Ladder** ([SkillLadder.tsx](src/components/SkillLadder.tsx))
   - **1. Why It Matters & Interview Facts** → **2. Memory Model Diagram** → **3. Interactive Step-Through Trace** → **4. Predict the Output** → **5. Reorder Lines (Parsons Problem)** → **6. Fix the Bug (4-Level Hint Ladder)** → **7. Write It Yourself** → **8. Explain It Back** → **9. Unaided Check** (updates BKT mastery & schedules `ts-fsrs` review).
4. **Practice Lab & Smart AST Watchdog** ([Workspace.tsx](src/components/Workspace.tsx), [pyodide.worker.js](public/workers/pyodide.worker.js))
   - In-browser **Python 3.13 + NumPy** Web Worker with a **5-second execution timeout** (`EXECUTION_TIMEOUT_MS = 5000`).
   - FutureCoder-inspired AST checks + friendly plain-English tracebacks + local variable snapshots + optional Socratic AI Coach (`/api/coach`).
5. **Hidden-Test Isolation & Zero-Help Proving Ground** ([ProvingGround.tsx](src/components/ProvingGround.tsx), [route.ts](src/app/api/grade/route.ts))
   - Reference solutions and hidden verification tests never leave the server; `/api/grade` grades against all visible + hidden tests via isolated local Python (or `JUDGE0_URL` if configured), rate-limited and Zod-validated.

## Commands

```bash
npm install
npm run dev              # Start locally at http://localhost:3000
npm run typecheck        # Strict TypeScript check
npm run test             # Run Vitest unit, content & grading suite
npm run content:validate # Validate all SkillNodes, RungItems, PlacementQuestions & Challenges
npm run build            # Production build
```
