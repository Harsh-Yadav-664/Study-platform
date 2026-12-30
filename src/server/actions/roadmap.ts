"use server";

import { Rating, type Grade } from "ts-fsrs";
import { z } from "zod";
import { checkId as makeCheckId, getCard, getCheck, getTopic, hasRoadmap } from "@/content/roadmap";
import { TRACK_IDS } from "@/content/tracks";
import { gradeOrder, orderIndices, verifyCheckSet } from "@/server/roadmap";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { ActionError, requireUser, run, type ActionResult } from "./guard";

/* ---------------- plan settings ---------------- */

const planSchema = z.object({
  track: z.enum(TRACK_IDS),
  goal: z.enum(["basics", "interview", "mastery"]),
  source: z.enum(["mine", "everyone"]),
  days: z.number().int().min(1).max(365),
  minutesPerDay: z.number().int().min(15).max(600),
});

/** Save (or rebuild) the plan for one track's roadmap. */
export async function saveStudyPlan(input: z.infer<typeof planSchema>): Promise<ActionResult<{ saved: true }>> {
  return run(async () => {
    const user = await requireUser("plan", 20);
    const { track, ...rest } = planSchema.parse(input);
    if (!hasRoadmap(track)) throw new ActionError("That subject has no roadmap yet.", "invalid");
    await rs.saveStudyPlan(user.id, track, rest);
    return { saved: true as const };
  });
}

const dropSchema = z.object({ key: z.enum([...TRACK_IDS, "jd"]) });

/** Stop following a plan. Progress on its topics stays. */
export async function dropStudyPlan(input: z.infer<typeof dropSchema>): Promise<ActionResult<{ dropped: true }>> {
  return run(async () => {
    const user = await requireUser("plan", 20);
    await rs.deleteStudyPlan(user.id, dropSchema.parse(input).key);
    return { dropped: true as const };
  });
}

/* ---------------- reading ---------------- */

const readSchema = z.object({ topicId: z.string().max(80), depth: z.enum(["brief", "deep"]) });

export async function markTopicRead(input: z.infer<typeof readSchema>): Promise<ActionResult<{ saved: true }>> {
  return run(async () => {
    const user = await requireUser("topic-read", 60);
    const data = readSchema.parse(input);
    if (!getTopic(data.topicId)) throw new ActionError("Unknown topic.", "invalid");
    await rs.markTopicRead(user.id, data.topicId, data.depth);
    return { saved: true as const };
  });
}

/* ---------------- quick checks (graded here, answers never sent ahead) ---------------- */

const answerSchema = z.object({
  checkId: z.string().max(100),
  /** Multiple choice: the ORIGINAL option index (the browser maps its shuffle back). null = "I don't know, show me". */
  choice: z.number().int().min(0).max(4).nullable(),
  /** Order checks: the line ids in the learner's order. */
  lineIds: z.array(z.string().max(40)).min(3).max(9).optional(),
  timeMs: z.number().int().min(0).max(3_600_000),
  /**
   * topic: the quick check (scored). pretest: "guess first" before reading (a wrong guess is expected and
   * doesn't count as a miss). explain: the one question after an explanation.
   */
  mode: z.enum(["topic", "pretest", "explain"]).default("topic"),
  /** How sure the learner said they were: 1 guessing, 2 fairly sure, 3 sure */
  confidence: z.number().int().min(1).max(3).nullable().default(null),
});

export interface CheckFeedback {
  correct: boolean;
  /** The right option's index (multiple choice). Always 0 for order checks. */
  answer: number;
  /** Order checks: the lines in the right order, shown after answering. */
  order?: string[];
  why: string;
  attemptId: string;
}

export async function answerTopicCheck(input: z.input<typeof answerSchema>): Promise<ActionResult<CheckFeedback>> {
  return run(async () => {
    const user = await requireUser("topic-check", 60);
    const data = answerSchema.parse(input);
    const found = getCheck(data.checkId);
    if (!found) throw new ActionError("Unknown question.", "invalid");
    const { check } = found;
    let correct: boolean;
    let code: string;
    let skipped = false;
    if (check.kind === "order") {
      if (data.lineIds === undefined) {
        if (data.choice !== null) throw new ActionError("Put the lines in order first.", "invalid");
        correct = false;
        skipped = true;
        code = "skip";
      } else {
        const idx = orderIndices(data.checkId, check.options.length, data.lineIds);
        if (!idx) throw new ActionError("Those aren't this question's lines.", "invalid");
        correct = gradeOrder(check.options, idx);
        code = idx.join(",");
      }
    } else {
      if (data.lineIds !== undefined) throw new ActionError("Unknown answer.", "invalid");
      if (data.choice !== null && data.choice >= check.options.length) throw new ActionError("Unknown option.", "invalid");
      correct = data.choice === check.answer;
      skipped = data.choice === null;
      code = skipped ? "skip" : String(data.choice);
    }
    const attemptId = await store.recordAttempt({
      userId: user.id,
      itemId: data.checkId,
      mode: data.mode,
      code,
      passed: correct,
      timeMs: data.timeMs,
      hintsUsed: 0,
      solutionSeen: skipped,
      errorTags: [],
      confidence: data.confidence,
    });
    // Sure but wrong: the strongest sign the idea hasn't settled, so the topic comes back sooner.
    if (!correct && !skipped && data.confidence === 3 && data.mode !== "pretest") await rs.bumpShaky(user.id, found.topic.id);
    return {
      correct,
      answer: check.answer,
      ...(check.kind === "order" ? { order: [...check.options] } : {}),
      why: check.why,
      attemptId,
    };
  });
}

const finishSchema = z.object({
  topicId: z.string().max(80),
  attemptIds: z.array(z.string().uuid()).min(1).max(20),
  /** The question set this visit drew, as signed by the server */
  checkSet: z.object({ ids: z.array(z.string().max(100)).min(1).max(20), sig: z.string().max(100) }),
});

export interface TopicCheckResult {
  right: number;
  total: number;
  completed: boolean;
  reviewed: boolean;
}

/**
 * Score a finished quick check from the server's own attempt rows. Each visit draws a random
 * subset of the topic's questions and signs it; finishing needs one answer to each drawn question.
 */
export async function finishTopicCheck(input: z.infer<typeof finishSchema>): Promise<ActionResult<TopicCheckResult>> {
  return run(async () => {
    const user = await requireUser("topic-finish", 20);
    const data = finishSchema.parse(input);
    const topic = getTopic(data.topicId);
    if (!topic) throw new ActionError("Unknown topic.", "invalid");
    const all = new Set(topic.checks.map((_, i) => makeCheckId(topic.id, i)));
    const drawn = new Set(data.checkSet.ids);
    if (
      drawn.size !== data.checkSet.ids.length ||
      ![...drawn].every((id) => all.has(id)) ||
      !verifyCheckSet(user.id, topic.id, data.checkSet.ids, data.checkSet.sig)
    )
      throw new ActionError("This question set has expired. Reload the page.", "invalid");
    const rows = await rs.topicAttempts(user.id, data.attemptIds);
    const byCheck = new Map<string, boolean>();
    for (const r of rows) if (r.mode === "topic" && drawn.has(r.itemId)) byCheck.set(r.itemId, r.passed);
    if (byCheck.size < drawn.size || rows.length !== data.attemptIds.length) throw new ActionError("Answer every question first.", "invalid");
    const right = [...byCheck.values()].filter(Boolean).length;
    const progress = (await rs.getTopicProgress(user.id)).get(topic.id);
    const res = await rs.recordTopicCheck(user.id, topic.id, right, drawn.size, progress);
    return { right, total: drawn.size, ...res };
  });
}

/* ---------------- interview question cards ---------------- */

const rateSchema = z.object({ cardId: z.string().max(100), rating: z.enum(["again", "hard", "good", "easy"]) });

const RATING: Record<z.infer<typeof rateSchema>["rating"], Grade> = {
  again: Rating.Again,
  hard: Rating.Hard,
  good: Rating.Good,
  easy: Rating.Easy,
};

export async function rateInterviewCard(input: z.infer<typeof rateSchema>): Promise<ActionResult<{ dueInDays: number }>> {
  return run(async () => {
    const user = await requireUser("card", 90);
    const data = rateSchema.parse(input);
    if (!getCard(data.cardId)) throw new ActionError("Unknown card.", "invalid");
    // Space the card toward the nearest deadline that covers its topic.
    const found = getCard(data.cardId)!;
    const plans = (await rs.getStudyPlans(user.id)).filter(
      (p) => p.planKey === found.topic.track || (p.planKey === "jd" && p.topicIds?.includes(found.topic.id))
    );
    const daysLeft = plans.length ? Math.min(...plans.map((p) => rs.planDaysLeft(p))) : null;
    const next = await rs.rateCard(user.id, data.cardId, RATING[data.rating], daysLeft);
    const dueInDays = Math.max(0, Math.round((new Date(next.due).getTime() - Date.now()) / 86_400_000));
    return { dueInDays };
  });
}
