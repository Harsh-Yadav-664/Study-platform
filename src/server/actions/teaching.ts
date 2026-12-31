"use server";

import { z } from "zod";
import { allTopics, checkId, getTopic, getTopicRaw, topicLang } from "@/content/roadmap";
import { topicUse } from "@/content/uses";
import { t } from "@/lib/i18n";
import { getLang } from "@/lib/i18n/server";
import { aiDailyLimit, aiRepliesToday } from "@/server/coach";
import { estimateCostUsd, isLlmConfigured, llmComplete } from "@/server/coach/llm";
import {
  buildExplainPrompt,
  buildTeachbackPrompt,
  explainSystemPrompt,
  parseTeachback,
  teachbackSystemPrompt,
} from "@/server/coach/teachPrompt";
import { toPublicCheck, type PublicCheck } from "@/server/roadmap";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import {
  builtInExplanation,
  EXPLAIN_STYLES,
  isStuck,
  nextStyle,
  pickFollowUp,
  pickWorked,
  provenStyle,
  rankStyles,
  styleStats,
  teachbackPassed,
  type BuiltInWords,
  type ExplainStyle,
} from "@/server/learner/teaching";
import * as ts from "@/server/learner/teachingStore";
import { ActionError, requireUser, run, type ActionResult } from "./guard";

const MAX_IDS = 20;

/** The framing words of the built-in explanations, in the reader's language. */
function words(lang: "en" | "hi"): BuiltInWords {
  return {
    focusOn: t(lang, "teach.bi.focusOn"),
    inShort: t(lang, "teach.bi.inShort"),
    picture: t(lang, "teach.bi.picture"),
    remember: t(lang, "teach.bi.remember"),
    walkThrough: t(lang, "teach.bi.walkThrough"),
    answerIs: t(lang, "teach.bi.answerIs"),
    why: t(lang, "teach.bi.why"),
    realUses: t(lang, "teach.bi.realUses"),
    tryIt: t(lang, "teach.bi.tryIt"),
    trap: t(lang, "teach.bi.trap"),
    commonMixup: t(lang, "teach.bi.commonMixup"),
    builds: t(lang, "teach.bi.builds"),
    noneBefore: t(lang, "teach.bi.noneBefore"),
    fromDeep: t(lang, "teach.bi.fromDeep"),
    askedAs: t(lang, "teach.bi.askedAs"),
  };
}

/** Up to two earlier topics in the same track this one builds on, nearest first. */
function earlierTopics(topicId: string) {
  const tp = getTopic(topicId)!;
  const list = allTopics(tp.track);
  return list
    .slice(Math.max(0, tp.order - 2), tp.order)
    .reverse()
    .map((b) => ({ id: b.id, title: b.title, remember: b.hook?.remember ?? null }));
}

/** May this learner get one more AI reply today? (Explanations share the coach's daily limit.) */
async function aiAllowed(userId: string): Promise<boolean> {
  if (!isLlmConfigured()) return false;
  const limit = aiDailyLimit();
  if (limit === 0) return false;
  try {
    return (await aiRepliesToday(userId)) < limit;
  } catch {
    return false;
  }
}

/* ---------------- what has worked for this learner ---------------- */

export interface LearnerStyles {
  /** Best for this learner first */
  ranked: ExplainStyle[];
  /** A style that has clearly worked (2+ rated tries, half or more clicked) */
  proven: { style: ExplainStyle; tried: number; clicked: number } | null;
  /** Styles already tried on this topic, oldest first */
  triedHere: ExplainStyle[];
  /** "Still not" answers on this topic */
  notClickedHere: number;
}

async function learnerStyles(userId: string, topicId: string): Promise<LearnerStyles & { suggested: ExplainStyle }> {
  const history = await ts.explainHistory(userId);
  const stats = styleStats(history);
  const here = history.filter((h) => h.topicId === topicId).reverse();
  const triedHere = here.map((h) => h.style).filter((s): s is ExplainStyle => (EXPLAIN_STYLES as readonly string[]).includes(s));
  return {
    suggested: nextStyle(stats, triedHere),
    ranked: rankStyles(stats),
    proven: provenStyle(stats),
    triedHere,
    notClickedHere: here.filter((h) => h.clicked === false).length,
  };
}

const topicOnly = z.object({ topicId: z.string().min(1).max(80) });

/** For the topic page: which way to offer first, and what has worked for this learner so far. */
export async function getLearnerStyles(input: z.infer<typeof topicOnly>): Promise<ActionResult<LearnerStyles & { suggested: ExplainStyle }>> {
  return run(async () => {
    const user = await requireUser("teach-styles", 60);
    const { topicId } = topicOnly.parse(input);
    if (!getTopic(topicId)) throw new ActionError("Unknown topic.", "invalid");
    return learnerStyles(user.id, topicId);
  });
}

/* ---------------- explain it another way ---------------- */

const explainSchema = z.object({
  topicId: z.string().min(1).max(80),
  style: z.enum(EXPLAIN_STYLES),
  /** Index into the topic's covers, or null for "the whole idea" */
  point: z.number().int().min(0).max(40).nullable(),
  /** Optional: what confuses them, in their words. Sent to the AI model only; never stored. */
  confusion: z.string().max(500).default(""),
  /** This visit's quick-check ids, so the worked example and follow-up never give those away */
  exclude: z.array(z.string().max(100)).max(MAX_IDS).default([]),
});

export interface Explanation {
  eventId: string;
  style: ExplainStyle;
  markdown: string;
  source: "llm" | "built-in";
  /** One quick question to check it landed (graded by answerTopicCheck with mode "explain") */
  followUp: PublicCheck | null;
  /** Ids used in this explanation, to keep out of the next follow-up */
  used: string[];
  /** The learner has said "still not" this many times on this topic: time to go back a step */
  stuck: boolean;
  before: { id: string; title: string }[];
}

export async function explainAgain(input: z.input<typeof explainSchema>): Promise<ActionResult<Explanation>> {
  return run(async () => {
    const user = await requireUser("teach-explain", 12);
    const data = explainSchema.parse(input);
    const topic = getTopic(data.topicId);
    const raw = getTopicRaw(data.topicId);
    if (!topic || !raw) throw new ActionError("Unknown topic.", "invalid");
    const lang = await getLang();
    const styles = await learnerStyles(user.id, topic.id);
    const before = earlierTopics(topic.id);
    const turn = styles.triedHere.filter((s) => s === data.style).length;

    const checks = topic.checks.map((c, i) => ({ ...c, id: checkId(topic.id, i) }));
    const pointText = data.point !== null ? (topic.covers[data.point] ?? null) : null;
    const worked = pickWorked(data.style, checks, data.exclude, turn, pointText);
    const used = worked ? [worked.id] : [];

    let markdown: string | null = null;
    let source: "llm" | "built-in" = "built-in";
    if (await aiAllowed(user.id)) {
      const tried = styles.triedHere.filter((s) => s !== data.style);
      const reply = await llmComplete({
        system: explainSystemPrompt(lang),
        prompt: buildExplainPrompt({
          title: topic.title,
          covers: topic.covers,
          brief: topic.brief,
          deep: topic.deep,
          hook: topic.hook ?? null,
          style: data.style,
          point: data.point,
          confusion: data.confusion.trim(),
          tried,
          worksForThem: styles.proven ? [styles.proven.style] : [],
          before: before.map((b) => b.title),
        }),
        maxTokens: 600,
        temperature: 0.5,
      });
      if (reply?.text.trim()) {
        markdown = reply.text.trim();
        source = "llm";
        await store
          .logCoachMessage({
            userId: user.id,
            role: "assistant",
            content: `[explain ${data.style}] ${topic.id}`,
            model: reply.model,
            tokensIn: reply.tokensIn,
            tokensOut: reply.tokensOut,
            costUsd: estimateCostUsd(reply.model, reply.tokensIn ?? 0, reply.tokensOut ?? 0),
          })
          .catch(() => undefined);
      }
    }
    if (!markdown) {
      markdown = builtInExplanation({
        style: data.style,
        title: topic.title,
        brief: topic.brief,
        deep: topic.deep,
        covers: topic.covers,
        point: data.point,
        hook: topic.hook ?? null,
        cards: topic.interview.map((c) => ({ q: c.q, a: c.a })),
        uses: topicUse(topic.id),
        before,
        worked: worked
          ? {
              kind: worked.kind,
              prompt: worked.prompt,
              code: worked.kind === "fill" ? (worked.code ?? "").replace("____", worked.options[worked.answer]) : (worked.code ?? null),
              answer: worked.options[worked.answer],
              why: worked.why,
              lang: worked.lang ?? topicLang(topic.id),
            }
          : null,
        words: words(lang),
      });
    }

    const eventId = await ts.recordExplain({ userId: user.id, topicId: topic.id, style: data.style, point: data.point, source });
    const follow = pickFollowUp(checks, [...data.exclude, ...used], turn);
    return {
      eventId,
      style: data.style,
      markdown,
      source,
      followUp: follow ? toPublicCheck(follow.id, topic.checks[Number(follow.id.split("#c")[1])]) : null,
      used,
      stuck: isStuck(styles.notClickedHere),
      before: before.map(({ id, title }) => ({ id, title })),
    };
  });
}

const rateSchema = z.object({ eventId: z.string().uuid(), clicked: z.boolean() });

/** "Did that one click?" Saves the answer; a "still not" marks the topic shaky so it comes back sooner. */
export async function rateExplanation(input: z.infer<typeof rateSchema>): Promise<ActionResult<{ next: ExplainStyle; stuck: boolean }>> {
  return run(async () => {
    const user = await requireUser("teach-rate", 60);
    const data = rateSchema.parse(input);
    const res = await ts.rateExplain(user.id, data.eventId, data.clicked);
    if (!res) throw new ActionError("Unknown explanation.", "invalid");
    if (!data.clicked && !res.already) await rs.bumpShaky(user.id, res.topicId);
    const styles = await learnerStyles(user.id, res.topicId);
    return { next: styles.suggested, stuck: isStuck(styles.notClickedHere) };
  });
}

/* ---------------- teach it back ---------------- */

const teachSchema = z.object({
  topicId: z.string().min(1).max(80),
  /** Their explanation. Sent to the AI model when one is set up; never stored. */
  text: z.string().max(2000).default(""),
  /** Self-check (no AI): the covers indices they ticked as explained */
  ticked: z.array(z.number().int().min(0).max(40)).max(40).optional(),
});

export interface TeachbackResult {
  source: "llm" | "self";
  covered: number[];
  wrong: number[];
  feedback: string | null;
  total: number;
  passed: boolean;
}

/**
 * Feynman's test: explain it in your own words. With an AI model the explanation is marked against the
 * topic's points; without one, the learner ticks the points they managed to explain.
 */
export async function teachBack(input: z.input<typeof teachSchema>): Promise<ActionResult<TeachbackResult>> {
  return run(async () => {
    const user = await requireUser("teach-back", 8);
    const data = teachSchema.parse(input);
    const topic = getTopic(data.topicId);
    if (!topic) throw new ActionError("Unknown topic.", "invalid");
    const total = topic.covers.length;
    const lang = await getLang();
    let result: Omit<TeachbackResult, "passed"> | null = null;

    if (data.ticked) {
      const covered = [...new Set(data.ticked.filter((i) => i < total))].sort((a, b) => a - b);
      result = { source: "self", covered, wrong: [], feedback: null, total };
    } else {
      const text = data.text.trim();
      if (text.split(/\s+/).length < 8) throw new ActionError(t(lang, "teach.back.tooShort"), "invalid");
      if (!(await aiAllowed(user.id))) throw new ActionError(t(lang, "teach.back.needsAi"), "unavailable");
      const reply = await llmComplete({
        system: teachbackSystemPrompt(lang),
        prompt: buildTeachbackPrompt(topic.title, topic.covers, topic.hook?.remember ?? null, text),
        maxTokens: 400,
        temperature: 0.2,
      });
      const mark = reply ? parseTeachback(reply.text, total) : null;
      if (!reply || !mark) throw new ActionError(t(lang, "teach.back.failed"), "unavailable");
      await store
        .logCoachMessage({
          userId: user.id,
          role: "assistant",
          content: `[teach-back] ${topic.id}`,
          model: reply.model,
          tokensIn: reply.tokensIn,
          tokensOut: reply.tokensOut,
          costUsd: estimateCostUsd(reply.model, reply.tokensIn ?? 0, reply.tokensOut ?? 0),
        })
        .catch(() => undefined);
      result = { source: "llm", ...mark, total };
    }

    const passed = teachbackPassed(result.covered.length, total);
    await ts.recordTeachback({ userId: user.id, topicId: topic.id, covered: result.covered.length, total, source: result.source });
    if (!passed) await rs.bumpShaky(user.id, topic.id);
    return { ...result, passed };
  });
}

/** Whether "Teach it back" is marked by AI here (otherwise it's a self-check list). */
export async function teachbackMode(): Promise<ActionResult<{ ai: boolean }>> {
  return run(async () => {
    await requireUser("teach-mode", 60);
    return { ai: isLlmConfigured() && aiDailyLimit() > 0 };
  });
}
