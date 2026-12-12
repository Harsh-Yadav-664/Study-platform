# LogicForge v1 — Practical Python, AI/ML Engineering & Solo Skill Proving Ground

> **Break the AI coding crutch.** Revise practical Python from scratch to AI/ML engineer level, practice with real-time AST diagnostics & Socratic coaching, and verify what you can build solo in a strict zero-help Proving Ground.

## What Makes LogicForge Different

1. **Approach-First Thinking (Before Typing Code)**
   - Before writing code, evaluate candidate algorithms/designs, time-space trade-offs, and why fragile solutions break.
2. **Zero-Cost In-Browser Python 3.13 + NumPy Sandbox (`pyodide`)**
   - Runs real CPython + NumPy safely inside an isolated Web Worker—zero Docker setup, zero server RCE risk, instant infinite-loop reset.
3. **FutureCoder-Inspired AST & Friendly Traceback Watchdog**
   - Static AST analysis catches mutable default traps (`def f(x=[])`), mutating lists while iterating, Python loops in NumPy vectorization tasks, $O(n^2)$ nested loops, and missing OOP class methods.
   - Plain-English exception translation with local variable snapshots (`NameError` typo hints, `NoneType` diagnostics, `KeyError` suggestions).
   - Behavioral edit-churn & repeated-failure check-ins that nudge without spoiling answers.
4. **Optional Socratic AI Coach (`/api/coach`)**
   - Works 100% offline/without keys using the built-in AST Watchdog, OR connect Gemini, Groq, OpenAI, or local Ollama in Settings. Strictly prompted to coach—never dump copy-paste solutions.
5. **The Proving Ground (No-Help Mode) & Solo Readiness Report**
   - Locks out all hints, concept cards, approach selectors, and AI chat, monitors large pastes, tracks solo time, and produces a **Solo Confidence Score**, **Hint/AI Dependency Ratio**, **Recurring Mistake Patterns**, and a **7/14/30-Day Custom Sprint Plan**.

## Curriculum Tracks (18 Verified Interactive Challenges)

- **Track 1 — Python Rapid Revision:** Mutability & Deep Copy Guards, Log Aggregation & Multi-Key Sorting, **Car Showroom & Order Engine (Practical OOP)**, Defensive JSON Payload Normalizer, Resilient Retry Decorator, Lazy Streaming Batch Generator.
- **Track 2 — AI / ML Engineer Python:** Vectorized NumPy Z-Score Scaling, Top-K Cosine Semantic Search, Numerically Stable Batch Softmax, RAG Document Chunker with Overlap, LLM JSON Output Schema Guard, Sliding-Window API Rate Limiter.
- **Track 3 — Practical Logic & Patterns:** Single-Pass Transaction Pair Finder, Peak Token Burst Sliding Window, GPU Cluster Busy-Interval Merger, O(1) Prompt LRU Cache, Config/JSON Stack Bracket Validator, AI Pipeline DAG Topological Sort.

## Local Setup

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Optional: copy `.env.example` to `.env.local` if you want server-side Gemini/OpenAI/Groq keys preconfigured (otherwise users can configure keys in the UI Settings modal or use the built-in zero-key AST Watchdog).
