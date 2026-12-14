"use server";

import { z } from "zod";
import { PATH_IDS, type PathId } from "@/content/schema";
import { curriculumFor, getItem, getItemsForSkill, getSkill } from "@/content/registry";
import { askCoach } from "@/server/coach";
import { toPublicItem, type PublicItem } from "@/server/content/public";
import { answerSchema, gradeItem, type GradeResult } from "@/server/grading";
import { judgeMode } from "@/server/judge";
import { classifyMastery } from "@/server/learner/bkt";
import { INTERVIEW_MINUTES, pickInterviewItems } from "@/server/learner/interview";
import {
  answerPlacement as answerPlacementState,
  createPlacement,
  nextPlacementQuestion,
  placementResult,
  type PlacementState,
} from "@/server/learner/placement";
import * as store from "@/server/learner/store";
import { ActionError, requestHost, requireUser, run, type ActionResult } from "./guard";

const pathIdSchema = z.enum(PATH_IDS);

/* ---------------- setup ---------------- */

const setupSchema = z.object({
  pathId: pathIdSchema,
  dailyMinutes: z.number().int().min(10).max(180),
  targetDate: z.string().date().nullable(),
});

export async function saveSetup(input: z.infer<typeof setupSchema>): Promise<ActionResult<{ saved: true }>> {
  return run(async () => {
    const user = await requireUser("setup", 20);
    const data = setupSchema.parse(input);
    await store.saveEnrollment(user.id, {
      pathId: data.pathId,
      dailyMinutes: data.dailyMinutes,
      targetDate: data.targetDate ? new Date(`${data.targetDate}T00:00:00Z`) : null,
    });
    return { saved: true as const };
  });
}

/* ---------------- placement ---------------- */

export interface PlacementStep {
  runId: string;
  question: PublicItem | null;
  asked: number;
  maxQuestions: number;
  feedback?: { correct: boolean; explanation: string; correctChoice?: number; skipped: boolean };
  summary?: { known: number; shaky: number; notLearned: number; startSkill: string | null };
}

const itemsFor = (skillId: string) => getItemsForSkill(skillId);

async function requireEnrollment(userId: string) {
  const e = await store.getEnrollment(userId);
  if (!e) throw new ActionError("Pick what you're learning first.", "forbidden");
  return e;
}

function summarize(pathId: PathId, pk: Record<string, number>): PlacementStep["summary"] {
  const curriculum = curriculumFor(pathId);
  const statuses = curriculum.map((s) => classifyMastery(pk[s.id] ?? 0.2));
  const start = curriculum.find((s) => classifyMastery(pk[s.id] ?? 0.2) === "not_learned");
  return {
    known: statuses.filter((s) => s === "known").length,
    shaky: statuses.filter((s) => s === "shaky").length,
    notLearned: statuses.filter((s) => s === "not_learned").length,
    startSkill: start?.title ?? null,
  };
}

export async function startPlacement(): Promise<ActionResult<PlacementStep>> {
  return run(async () => {
    const user = await requireUser("placement-start", 10);
    const enrollment = await requireEnrollment(user.id);
    const pathId = enrollment.pathId as PathId;
    const state = nextPlacementQuestion(createPlacement(curriculumFor(pathId)), itemsFor);
    const runId = await store.createPlacementRun(user.id, pathId, state as unknown as Record<string, unknown>);
    const item = state.currentItemId ? getItem(state.currentItemId) : undefined;
    return { runId, question: item ? toPublicItem(item) : null, asked: 0, maxQuestions: 10 };
  });
}

const placementAnswerSchema = z.object({
  runId: z.string().uuid(),
  itemId: z.string().max(80),
  choice: z.number().int().min(0).max(10).nullable(),
});

export async function answerPlacement(input: z.infer<typeof placementAnswerSchema>): Promise<ActionResult<PlacementStep>> {
  return run(async () => {
    const user = await requireUser("placement", 60);
    const data = placementAnswerSchema.parse(input);
    const runRow = await store.getPlacementRun(user.id, data.runId);
    if (!runRow || runRow.done) throw new ActionError("This check is already finished.", "forbidden");
    const state = runRow.state as unknown as PlacementState;
    if (state.currentItemId !== data.itemId) throw new ActionError("That question isn't the current one.", "invalid");
    const item = getItem(data.itemId);
    if (!item || item.kind !== "mcq") throw new ActionError("Unknown question.", "invalid");

    const skipped = data.choice === null;
    const correct = !skipped && data.choice === item.answer;
    await store.recordAttempt({
      userId: user.id,
      itemId: item.id,
      mode: "placement",
      passed: correct,
      timeMs: 0,
      hintsUsed: 0,
      solutionSeen: false,
      errorTags: [],
    });
    const next = answerPlacementState(state, { itemId: item.id, correct, skipped }, itemsFor);
    await store.updatePlacementRun(runRow.id, next as unknown as Record<string, unknown>, next.done);
    const feedback = { correct, skipped, explanation: item.explanation, correctChoice: item.answer };

    if (next.done) {
      const pk = placementResult(next);
      await store.seedMastery(user.id, pk);
      return {
        runId: runRow.id,
        question: null,
        asked: next.history.length,
        maxQuestions: 10,
        feedback,
        summary: summarize(runRow.pathId as PathId, pk),
      };
    }
    const nextItem = next.currentItemId ? getItem(next.currentItemId) : undefined;
    return {
      runId: runRow.id,
      question: nextItem ? toPublicItem(nextItem) : null,
      asked: next.history.length,
      maxQuestions: 10,
      feedback,
    };
  });
}

/** "I'm new to coding": skip the check and start at the very beginning. */
export async function startFromZero(): Promise<ActionResult<{ done: true }>> {
  return run(async () => {
    const user = await requireUser("placement", 10);
    const enrollment = await requireEnrollment(user.id);
    const pk = Object.fromEntries(curriculumFor(enrollment.pathId as PathId).map((s) => [s.id, 0.15]));
    await store.seedMastery(user.id, pk);
    return { done: true as const };
  });
}

/* ---------------- answering ---------------- */

const submitSchema = z.object({
  itemId: z.string().max(80),
  answer: answerSchema,
  timeMs: z.number().int().min(0).max(3_600_000),
  context: z.enum(["lesson", "review", "prove", "interview"]),
  interviewId: z.string().uuid().optional(),
});

export interface SubmitResult {
  grade: GradeResult;
  firstTry: boolean;
  soloCounted: boolean;
  skillStatus: "not_learned" | "shaky" | "known";
  /** In an interview, details are held back until the end */
  interviewHeld?: boolean;
}

export async function submitAnswer(input: z.infer<typeof submitSchema>): Promise<ActionResult<SubmitResult>> {
  return run(async () => {
    const user = await requireUser("submit", 40);
    const data = submitSchema.parse(input);
    const item = getItem(data.itemId);
    if (!item) throw new ActionError("Unknown exercise.", "invalid");

    let mode: store.AttemptMode =
      data.context === "review" ? "review" : item.role === "check" || data.context === "prove" ? "check" : "practice";
    if (data.context === "interview") {
      const iv = data.interviewId ? await store.getInterview(user.id, data.interviewId) : null;
      if (!iv || iv.finishedAt || !iv.itemIds.includes(item.id) || iv.endsAt.getTime() < Date.now()) {
        throw new ActionError("This interview has ended.", "forbidden");
      }
      mode = "interview";
    }
    if (item.kind === "code" && judgeMode() === "off") {
      throw new ActionError("Code checking isn't set up on this server yet.", "unavailable");
    }

    const grade = await gradeItem(item, data.answer, { requestHost: await requestHost() });
    if (grade.judge === "unavailable") throw new ActionError("Code checking isn't available from here.", "unavailable");
    if (grade.judge === "crash") throw new ActionError(`The code checker had a problem: ${grade.judgeMessage}`, "unavailable");

    const help = await store.helpUsed(user.id, item.id);
    const prior = await store.recentAttemptCount(user.id, item.id);
    const firstTry = prior === 0;
    const attemptId = await store.recordAttempt({
      userId: user.id,
      itemId: item.id,
      mode,
      code: data.answer.kind === "code" ? data.answer.code : data.answer.kind === "explain" ? data.answer.text : "",
      passed: grade.correct,
      timeMs: data.timeMs,
      hintsUsed: help.hints,
      solutionSeen: help.solutionSeen,
      errorTags: grade.mistakeTags,
    });
    await store.bumpMistakes(user.id, grade.mistakeTags, attemptId);

    let skillStatus = classifyMastery(0.2);
    if (mode === "interview") {
      // scored when the interview ends
      const m = await store.getMasteryMap(user.id);
      skillStatus = m[item.skillId]?.status ?? "not_learned";
      return {
        grade: {
          correct: grade.correct,
          explanation: "",
          tests: grade.tests?.map((t) => (t.hidden ? { name: "hidden test", hidden: true, passed: t.passed } : t)),
          error: grade.error,
          stdout: grade.stdout,
          judge: grade.judge,
          judgeMessage: grade.judgeMessage,
          mistakeTags: [],
        },
        firstTry,
        soloCounted: false,
        skillStatus,
        interviewHeld: true,
      };
    }

    // First try counts. Retries teach, but don't move the map.
    if (firstTry) {
      const next = await store.observeSkill(user.id, item.skillId, {
        correct: grade.correct,
        hintsUsed: help.hints,
        solutionSeen: help.solutionSeen,
        mode: mode === "practice" ? "practice" : mode === "review" ? "review" : "check",
        errorKind: grade.error?.type === "SyntaxError" ? "syntax" : grade.correct ? "none" : "logic",
      });
      skillStatus = next.status;
      if (mode === "check" || mode === "review") {
        await store.scheduleSkillReview(user.id, item.skillId, {
          passed: grade.correct,
          hintsUsed: help.hints,
          timeSeconds: Math.round(data.timeMs / 1000),
        });
      }
    } else {
      skillStatus = (await store.getMasteryMap(user.id))[item.skillId]?.status ?? "not_learned";
    }
    const soloCounted = firstTry && mode !== "practice" && grade.correct && help.hints === 0 && !help.solutionSeen;
    return { grade, firstTry, soloCounted, skillStatus };
  });
}

/* ---------------- help ---------------- */

const itemOnly = z.object({ itemId: z.string().max(80) });

async function assertHelpAllowed(userId: string, itemId: string) {
  const item = getItem(itemId);
  if (!item) throw new ActionError("Unknown exercise.", "invalid");
  if (item.role === "check") throw new ActionError("Solo checks are no-help on purpose. That's what makes them count.", "forbidden");
  if (await store.activeInterviewForItem(userId, itemId)) throw new ActionError("No help in the interview room.", "forbidden");
  return item;
}

export async function getHint(input: z.infer<typeof itemOnly>): Promise<ActionResult<{ level: number; text: string; last: boolean }>> {
  return run(async () => {
    const user = await requireUser("hint", 30);
    const { itemId } = itemOnly.parse(input);
    const item = await assertHelpAllowed(user.id, itemId);
    if (!item.hints) throw new ActionError("No hints for this one.", "invalid");
    const used = await store.helpUsed(user.id, itemId);
    const level = Math.min(4, used.hints + 1);
    if (level > used.hints) await store.logItemEvent(user.id, itemId, "hint", level);
    return { level, text: item.hints[level - 1], last: level === 4 };
  });
}

/** Hints already revealed on this item (so a page reload shows them again). */
export async function getRevealedHints(input: z.infer<typeof itemOnly>): Promise<ActionResult<string[]>> {
  return run(async () => {
    const user = await requireUser("hint-read", 120);
    const { itemId } = itemOnly.parse(input);
    const item = getItem(itemId);
    if (!item?.hints || item.role === "check") return [];
    const used = await store.helpUsed(user.id, itemId);
    return item.hints.slice(0, used.hints);
  });
}

/**
 * The learner's choice: the answer is always one tap away on practice items.
 * Seeing it is logged, so that attempt counts as assisted and the skill map doesn't move on it.
 * Solo checks and the interview room stay no-help, because they're the proof.
 */
export async function revealSolution(input: z.infer<typeof itemOnly>): Promise<ActionResult<{ solution: string; explanation: string }>> {
  return run(async () => {
    const user = await requireUser("solution", 20);
    const { itemId } = itemOnly.parse(input);
    const item = await assertHelpAllowed(user.id, itemId);
    await store.logItemEvent(user.id, itemId, "solution");
    const solution =
      item.kind === "code"
        ? item.solution
        : item.kind === "mcq"
          ? `${String.fromCharCode(65 + item.answer)}. ${item.options[item.answer]}`
          : item.kind === "order"
            ? item.lines.join("\n")
            : item.sample;
    return { solution, explanation: item.explanation };
  });
}

const coachSchema = z.object({
  itemId: z.string().max(80),
  question: z.string().min(1).max(600),
  code: z.string().max(20_000).optional(),
  lastError: z.object({ type: z.string().max(60), message: z.string().max(300), line: z.number().int().nullable() }).nullable().optional(),
  failedTests: z.array(z.string().max(120)).max(10).optional(),
});

export async function coach(input: z.infer<typeof coachSchema>): Promise<ActionResult<{ text: string; source: "llm" | "built-in" }>> {
  return run(async () => {
    const user = await requireUser("coach", 15);
    const data = coachSchema.parse(input);
    const item = await assertHelpAllowed(user.id, data.itemId);
    const [mistakeRows, help] = await Promise.all([store.topMistakes(user.id, 5), store.helpUsed(user.id, item.id)]);
    const reply = await askCoach({
      item,
      code: data.code,
      question: data.question,
      lastError: data.lastError ?? null,
      failedTests: data.failedTests,
      mistakeTags: mistakeRows.map((m) => m.tag),
      hintsSeen: help.hints,
    });
    await store.logCoachMessage({ userId: user.id, role: "user", content: data.question, model: reply.model });
    await store.logCoachMessage({
      userId: user.id,
      role: "assistant",
      content: reply.text,
      model: reply.model,
      tokensIn: reply.tokensIn,
      tokensOut: reply.tokensOut,
    });
    return { text: reply.text, source: reply.source };
  });
}

/* ---------------- interview ---------------- */

export async function startInterview(): Promise<ActionResult<{ id: string }>> {
  return run(async () => {
    const user = await requireUser("interview", 5);
    const enrollment = await requireEnrollment(user.id);
    const curriculum = curriculumFor(enrollment.pathId as PathId);
    const m = await store.getMasteryMap(user.id);
    const ids = pickInterviewItems(curriculum, (id) => m[id]?.status ?? "not_learned", itemsFor);
    if (ids.length === 0) throw new ActionError("No interview questions available yet.", "invalid");
    if (judgeMode() === "off") throw new ActionError("Code checking isn't set up on this server yet.", "unavailable");
    const id = await store.createInterview(user.id, enrollment.pathId, ids, INTERVIEW_MINUTES);
    return { id };
  });
}

export interface InterviewReport {
  results: { itemId: string; skillId: string; title: string; passed: boolean; submitted: boolean; explanation: string }[];
  passed: number;
  total: number;
  minutesUsed: number;
}

export async function finishInterview(input: { id: string }): Promise<ActionResult<InterviewReport>> {
  return run(async () => {
    const user = await requireUser("interview", 10);
    const { id } = z.object({ id: z.string().uuid() }).parse(input);
    const iv = await store.getInterview(user.id, id);
    if (!iv) throw new ActionError("Interview not found.", "invalid");
    if (iv.finishedAt && iv.report) return iv.report as unknown as InterviewReport;

    const rows = (await store.attemptsForItems(user.id, iv.itemIds)).filter(
      (a) => a.mode === "interview" && a.createdAt >= iv.startedAt && a.createdAt <= new Date(iv.endsAt.getTime() + 15_000)
    );
    const results = iv.itemIds.map((itemId) => {
      const item = getItem(itemId)!;
      const mine = rows.filter((r) => r.itemId === itemId);
      const last = mine[mine.length - 1];
      return {
        itemId,
        skillId: item.skillId,
        title: getSkill(item.skillId)?.title ?? item.skillId,
        passed: Boolean(last?.passed),
        submitted: Boolean(last),
        explanation: item.explanation,
      };
    });
    for (const r of results) {
      await store.observeSkill(user.id, r.skillId, { correct: r.passed, mode: "check" });
      await store.scheduleSkillReview(user.id, r.skillId, { passed: r.passed, hintsUsed: 0, timeSeconds: 120 });
    }
    const end = Math.min(Date.now(), iv.endsAt.getTime());
    const report: InterviewReport = {
      results,
      passed: results.filter((r) => r.passed).length,
      total: results.length,
      minutesUsed: Math.max(1, Math.round((end - iv.startedAt.getTime()) / 60_000)),
    };
    await store.finishInterview(iv.id, report as unknown as Record<string, unknown>);
    return report;
  });
}
