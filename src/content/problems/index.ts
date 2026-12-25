import { readFile } from "node:fs/promises";
import path from "node:path";
import { gunzipSync } from "node:zlib";
import { z } from "zod";
import rawIndex from "./index.json";
import rawSolutions from "./solutions.json";

/**
 * The coding-problem bank, built by content-src/problems/build.py.
 * index.json: what the list and the problem page show (statement, examples, hints, starters).
 * solutions.json: approach and reference code, shown only when the learner asks.
 * cases/<id>.json.gz: every test, read on the server when a solution is graded; never sent to the browser.
 */
export const PROBLEM_LANGS = ["python", "cpp", "java"] as const;
export type ProblemLang = (typeof PROBLEM_LANGS)[number];
export const DIFFICULTIES = ["easy", "medium", "hard"] as const;
export type Difficulty = (typeof DIFFICULTIES)[number];

const langMap = z.object({ python: z.string(), cpp: z.string(), java: z.string() });
const problemSchema = z.object({
  id: z.string().regex(/^[a-z0-9]+(-[a-z0-9]+)*$/),
  title: z.string().min(3),
  difficulty: z.enum(DIFFICULTIES),
  track: z.enum(["dsa", "cp"]),
  patterns: z.array(z.string()).min(1),
  statement: z.string(),
  input: z.string(),
  output: z.string(),
  constraints: z.array(z.string()),
  hints: z.array(z.string()).min(2).max(4),
  complexity: z.string(),
  starter: langMap,
  examples: z.array(z.object({ input: z.string(), output: z.string() })).min(1),
  related: z.array(z.string()),
  compare: z.enum(["tokens", "float"]),
  testCount: z.number().int().min(1),
});
export type Problem = z.infer<typeof problemSchema>;

const solutionSchema = z.record(z.string(), z.object({ approach: z.string(), solution: langMap }));

let cache: { list: Problem[]; byId: Map<string, Problem> } | null = null;
function load() {
  if (!cache) {
    const list = z.array(problemSchema).parse(rawIndex);
    cache = { list, byId: new Map(list.map((p) => [p.id, p])) };
  }
  return cache;
}

export function allProblems(): Problem[] {
  return load().list;
}

export function getProblem(id: string): Problem | undefined {
  return load().byId.get(id);
}

let sols: z.infer<typeof solutionSchema> | null = null;
export function getSolution(id: string): { approach: string; solution: Record<ProblemLang, string> } | undefined {
  sols ??= solutionSchema.parse(rawSolutions);
  return sols[id];
}

export type ProblemCase = { input: string; output: string | { sha256: string; tokens: number } };

export function casesDir(): string {
  return path.join(process.cwd(), "src", "content", "problems", "cases");
}

/** Every test for a problem, examples first. Server only. */
export async function getCases(id: string): Promise<ProblemCase[]> {
  if (!getProblem(id)) throw new Error(`Unknown problem ${id}`);
  const buf = await readFile(path.join(casesDir(), `${id}.json.gz`));
  return JSON.parse(gunzipSync(buf).toString("utf8")) as ProblemCase[];
}

/** Patterns that appear on at least `min` problems, most common first, for the filter row. */
export function patternCounts(min = 3): { pattern: string; n: number }[] {
  const counts = new Map<string, number>();
  for (const p of allProblems()) for (const pat of p.patterns) counts.set(pat, (counts.get(pat) ?? 0) + 1);
  return [...counts]
    .filter(([, n]) => n >= min)
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .map(([pattern, n]) => ({ pattern, n }));
}

export function problemTotals() {
  const list = allProblems();
  return {
    problems: list.length,
    easy: list.filter((p) => p.difficulty === "easy").length,
    medium: list.filter((p) => p.difficulty === "medium").length,
    hard: list.filter((p) => p.difficulty === "hard").length,
    tests: list.reduce((n, p) => n + p.testCount, 0),
  };
}
