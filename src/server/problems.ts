import { randomUUID } from "node:crypto";
import { and, desc, eq } from "drizzle-orm";
import { allProblems, getCases, getProblem, type Difficulty, type Problem, type ProblemLang } from "@/content/problems";
import { getDb } from "@/server/db";
import { problemSubmissions } from "@/server/db/schema";
import { runTests, type TestOutcome } from "@/server/judge/tests";

export interface ProblemState {
  solved: boolean;
  /** Accepted with no hint or solution opened first. */
  solvedAlone: boolean;
  tried: boolean;
}

/** Solved / tried for each problem this learner has submitted. */
export async function problemStates(userId: string): Promise<Map<string, ProblemState>> {
  const db = await getDb();
  const rows = await db
    .select({ problemId: problemSubmissions.problemId, verdict: problemSubmissions.verdict, helped: problemSubmissions.helped })
    .from(problemSubmissions)
    .where(eq(problemSubmissions.userId, userId));
  const out = new Map<string, ProblemState>();
  for (const r of rows) {
    const s = out.get(r.problemId) ?? { solved: false, solvedAlone: false, tried: false };
    s.tried = true;
    if (r.verdict === "accepted") {
      s.solved = true;
      if (!r.helped) s.solvedAlone = true;
    }
    out.set(r.problemId, s);
  }
  return out;
}

export interface ProblemStats {
  solved: number;
  solvedAlone: number;
  byDifficulty: Record<Difficulty, { solved: number; total: number }>;
}

export function statsFrom(states: Map<string, ProblemState>, list: Problem[] = allProblems()): ProblemStats {
  const byDifficulty = { easy: { solved: 0, total: 0 }, medium: { solved: 0, total: 0 }, hard: { solved: 0, total: 0 } };
  let solved = 0;
  let solvedAlone = 0;
  for (const p of list) {
    byDifficulty[p.difficulty].total++;
    const s = states.get(p.id);
    if (s?.solved) {
      solved++;
      byDifficulty[p.difficulty].solved++;
    }
    if (s?.solvedAlone) solvedAlone++;
  }
  return { solved, solvedAlone, byDifficulty };
}

/** The learner's last submitted code for each language on one problem, so the editor reopens where they left off. */
export async function lastCode(userId: string, problemId: string): Promise<Partial<Record<ProblemLang, string>>> {
  const db = await getDb();
  const rows = await db
    .select({ lang: problemSubmissions.lang, code: problemSubmissions.code })
    .from(problemSubmissions)
    .where(and(eq(problemSubmissions.userId, userId), eq(problemSubmissions.problemId, problemId)))
    .orderBy(desc(problemSubmissions.createdAt))
    .limit(30);
  const out: Partial<Record<ProblemLang, string>> = {};
  for (const r of rows) if (!(r.lang in out)) out[r.lang as ProblemLang] = r.code;
  return out;
}

export interface Submitted {
  outcome: TestOutcome;
  /** First accepted submission on this problem. */
  firstSolve: boolean;
  /** A small failing test, shown so the learner can debug (big ones stay hidden). */
  failing?: { input: string; expected: string };
}

const SHOW_FAILING_MAX = 600;

/** Grades code on every test and records the result. */
export async function submitSolution(input: {
  userId: string;
  problemId: string;
  lang: ProblemLang;
  code: string;
  helped: boolean;
  requestHost: string | null;
}): Promise<Submitted> {
  const problem = getProblem(input.problemId);
  if (!problem) throw new Error("Unknown problem");
  const cases = await getCases(problem.id);
  const outcome = await runTests(input.lang, input.code, cases, { compare: problem.compare, requestHost: input.requestHost });
  if (!("verdict" in outcome)) return { outcome, firstSolve: false };
  const before = await problemStates(input.userId);
  const db = await getDb();
  await db.insert(problemSubmissions).values({
    id: randomUUID(),
    userId: input.userId,
    problemId: problem.id,
    lang: input.lang,
    verdict: outcome.verdict,
    passed: outcome.passed,
    total: outcome.total,
    ms: outcome.ms,
    helped: input.helped,
    code: input.code,
  });
  const firstSolve = outcome.verdict === "accepted" && !before.get(problem.id)?.solved;
  let failing: Submitted["failing"];
  if (outcome.failedAt !== undefined) {
    const c = cases[outcome.failedAt];
    if (c && typeof c.output === "string" && c.input.length <= SHOW_FAILING_MAX && c.output.length <= SHOW_FAILING_MAX) {
      failing = { input: c.input, expected: c.output };
    }
  }
  return { outcome, firstSolve, failing };
}

/** Runs the shown examples only (nothing recorded), with each example's output side by side. */
export async function runExamples(problemId: string, lang: ProblemLang, code: string, requestHost: string | null) {
  const problem = getProblem(problemId);
  if (!problem) throw new Error("Unknown problem");
  return runTests(lang, code, problem.examples, { compare: problem.compare, requestHost, keepGoing: true });
}

/** Problems that practise a roadmap topic, for links from the topic page. */
export function problemsForTopic(topicId: string): Problem[] {
  return allProblems().filter((p) => p.related.includes(topicId));
}
