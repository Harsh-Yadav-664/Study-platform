import { and, eq, gte, ne, sql } from "drizzle-orm";
import type { Item } from "@/content/schema";
import { askFor, mistakeLabelFor } from "@/lib/diagnosis";
import { errorMeanings } from "@/lib/errors";
import { getDb } from "@/server/db";
import { coachMessages } from "@/server/db/schema";
import { coachSystemPrompt } from "./prompts";
import { estimateCostUsd, isLlmConfigured as llmConfigured, llmComplete, type LlmArgs, type LlmResult } from "./llm";

export interface CoachInput {
  item: Item;
  code?: string;
  question: string;
  lastError?: { type: string; message: string; line: number | null } | null;
  failedTests?: string[];
  /** Patterns the grader spotted (known tags only); turned into questions, never fixes */
  diagnosis?: { tag: string; line: number | null; detail: string }[];
  mistakeTags: string[];
  hintsSeen: number;
  /** Who asks. Needed for the daily AI limit; without it the built-in coach answers. */
  userId?: string;
  /** The learner's interface language; Hindi learners get Hindi replies. */
  lang?: "en" | "hi";
  /** The way of explaining that has clicked for this learner before (from "explain it another way") */
  explainsBest?: string;
}

export interface CoachReply {
  text: string;
  source: "llm" | "built-in";
  model: string;
  tokensIn?: number;
  tokensOut?: number;
  /** Estimated USD for this reply (0 for the built-in coach or an unknown price). */
  costUsd?: number;
}

/** True when an AI model answers (AI_PROVIDER and its key are set). Otherwise the built-in coach does. */
export function isLlmConfigured(): boolean {
  return llmConfigured();
}

export const DEFAULT_AI_DAILY_LIMIT = 40;

/** AI_DAILY_LIMIT: AI coach replies per learner per day (UTC). 0 turns the AI off. Bad values fall back to 40. */
export function aiDailyLimit(env: Record<string, string | undefined> = process.env): number {
  const raw = env.AI_DAILY_LIMIT?.trim();
  if (!raw) return DEFAULT_AI_DAILY_LIMIT;
  const n = Number(raw);
  return Number.isInteger(n) && n >= 0 ? n : DEFAULT_AI_DAILY_LIMIT;
}

/** AI replies this learner got since midnight UTC, counted from the coach log. */
export async function aiRepliesToday(userId: string, now = new Date()): Promise<number> {
  const since = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
  const db = await getDb();
  const [row] = await db
    .select({ n: sql<number>`count(*)::int` })
    .from(coachMessages)
    .where(
      and(
        eq(coachMessages.userId, userId),
        eq(coachMessages.role, "assistant"),
        ne(coachMessages.model, "built-in"),
        gte(coachMessages.createdAt, since)
      )
    );
  return Number(row?.n ?? 0);
}

/** Words of the built-in coach, per language. */
const BUILT_IN = {
  en: {
    wantsAnswer: "I'll keep to hints, because solving it yourself is what sticks. If you'd rather see it, \"Show the answer\" above is there. Your call.",
    onLine: (n: number) => ` on line ${n}`,
    readError: "Read the last line of the error: it names what went wrong.",
    failing: (name: string) => `Your code runs, but "${name}" fails. Take that case's input and walk through your code line by line on paper. Where does it go a different way than you expect?`,
    lookAt: (n: number) => `Look at line ${n}. `,
    repeat: (tag: string) => `This is the "${tag}" trap again. It's come up before, so it's worth slowing down here.`,
    question: (q: string) => `Question for you: ${q}`,
    start: "Say in one sentence what the code should do with the first example. Then check if each line moves toward that.",
  },
  hi: {
    wantsAnswer: "मैं hints तक ही रहूँगा, क्योंकि खुद solve करने से ही बात याद रहती है। अगर आप answer देखना चाहें, तो ऊपर \"Show the answer\" है। फ़ैसला आपका।",
    onLine: (n: number) => `, line ${n} पर`,
    readError: "Error की आख़िरी line पढ़ें: उसमें लिखा होता है कि क्या गलत हुआ।",
    failing: (name: string) => `आपका code चलता है, पर "${name}" fail हो रहा है। उस case का input लेकर अपना code काग़ज़ पर line by line चलाएँ। कहाँ वह आपकी सोच से अलग रास्ता लेता है?`,
    lookAt: (n: number) => `Line ${n} देखें। `,
    repeat: (tag: string) => `यह फिर से "${tag}" वाली गलती है। यह पहले भी हो चुकी है, इसलिए यहाँ थोड़ा रुककर सोचना अच्छा रहेगा।`,
    question: (q: string) => `आपके लिए सवाल: ${q}`,
    start: "एक sentence में बताइए कि पहले example के साथ code को क्या करना चाहिए। फिर देखें कि हर line उस तरफ़ बढ़ती है या नहीं।",
  },
};

/** Hindi, Hinglish or Devanagari in the learner's question. */
export function writesHindi(text: string): boolean {
  return /[\u0900-\u097f]/.test(text) || /\b(kya|kaise|kyun|kyu|nahi|nahin|hai|hain|batao|samajh|mujhe|kar|karna|hota)\b/i.test(text);
}

/** The built-in coach: no AI key needed. Socratic, never gives the answer. */
export function builtInCoach(input: CoachInput): CoachReply {
  const lang = input.lang === "hi" || writesHindi(input.question) ? "hi" : "en";
  const w = BUILT_IN[lang];
  const parts: string[] = [];
  const q = input.question.toLowerCase();
  const wantsAnswer = /\b(answer|solution|solve it|full code|just tell|write it|bata do|batao|likh do)\b|जवाब|उत्तर|हल/.test(q);

  if (wantsAnswer) parts.push(w.wantsAnswer);
  if (input.lastError) {
    const meaning = errorMeanings(lang)[input.lastError.type];
    const where = input.lastError.line ? w.onLine(input.lastError.line) : "";
    parts.push(`${input.lastError.type}${where}. ${meaning ?? w.readError}`);
  } else if (input.failedTests && input.failedTests.length > 0) {
    parts.push(w.failing(input.failedTests[0]));
  }
  const spotted = (input.diagnosis ?? []).map((d) => ({ d, ask: askFor(d.tag, d.detail, lang) })).find((x) => x.ask);
  if (spotted) {
    const where = spotted.d.line ? w.lookAt(spotted.d.line) : "";
    parts.push(`${where}${spotted.ask}`);
  }
  const repeat = input.mistakeTags.find((t) => t === input.item.mistakeTag);
  if (repeat) parts.push(w.repeat(lang === "hi" ? mistakeLabelFor(repeat, "hi") : repeat.replace(/-/g, " ")));

  const hints = input.item.hints;
  if (hints) {
    const next = hints[Math.min(input.hintsSeen, 1)];
    parts.push(w.question(hints[0]));
    if (input.hintsSeen >= 1 && next !== hints[0]) parts.push(next);
  } else if (parts.length === 0) {
    parts.push(w.start);
  }
  return { text: parts.join("\n\n"), source: "built-in", model: "built-in" };
}

function buildContext(input: CoachInput): string {
  return [
    `Exercise (${input.item.role}, level ${input.item.level}): ${input.item.prompt}`,
    input.code ? `Their code:\n\`\`\`python\n${input.code.slice(0, 4000)}\n\`\`\`` : "",
    input.lastError ? `Error: ${input.lastError.type} on line ${input.lastError.line ?? "?"}: ${input.lastError.message}` : "",
    input.failedTests?.length ? `Failed tests: ${input.failedTests.join(", ")}` : "",
    input.diagnosis?.length
      ? `Patterns a code checker spotted (may be wrong; ask about them, don't fix them): ${input.diagnosis
          .map((d) => `${mistakeLabelFor(d.tag)}${d.line ? ` (line ${d.line})` : ""}`)
          .join("; ")}`
      : "",
    input.mistakeTags.length ? `Their recurring mistake tags: ${input.mistakeTags.join(", ")}` : "",
    input.explainsBest ? `Explanations that have clicked for them before use ${input.explainsBest}. Explain that way when you explain an idea.` : "",
    `They ask: ${input.question.slice(0, 600)}`,
  ]
    .filter(Boolean)
    .join("\n\n");
}

/** Strips anything that looks like a full code block longer than 2 lines (belt and braces). */
export function scrubCode(text: string): string {
  return text.replace(/```[\s\S]*?```/g, (block) => {
    const lines = block.split("\n").length - 2;
    return lines > 2 ? "(code removed: the coach doesn't write solutions)" : block;
  });
}

export interface CoachDeps {
  complete?: (args: LlmArgs) => Promise<LlmResult | null>;
  repliesToday?: (userId: string) => Promise<number>;
  configured?: () => boolean;
  limit?: number;
}

const LIMIT_NOTE = {
  en: "You've used today's AI coach replies, so the built-in coach is answering. More tomorrow.",
  hi: "आज के AI coach replies खत्म हो गए, इसलिए अभी built-in coach जवाब दे रहा है। कल फिर मिलेंगे।",
};

/**
 * The coach. Uses the configured AI model when there is one, the learner is under the daily limit
 * and the call works; otherwise the built-in coach answers. Never returns a full solution.
 */
export async function askCoach(input: CoachInput, deps: CoachDeps = {}): Promise<CoachReply> {
  const configured = deps.configured ?? isLlmConfigured;
  if (!configured() || !input.userId) return builtInCoach(input);

  const limit = deps.limit ?? aiDailyLimit();
  if (limit === 0) return builtInCoach(input);
  let used: number;
  try {
    used = await (deps.repliesToday ?? aiRepliesToday)(input.userId);
  } catch {
    // Can't count, so don't spend.
    return builtInCoach(input);
  }
  if (used >= limit) {
    const fallback = builtInCoach(input);
    return { ...fallback, text: `${LIMIT_NOTE[input.lang === "hi" ? "hi" : "en"]}\n\n${fallback.text}` };
  }

  const reply = await (deps.complete ?? llmComplete)({
    system: coachSystemPrompt(input.lang === "hi" ? "hi" : "en"),
    prompt: buildContext(input),
    maxTokens: 350,
    temperature: 0.4,
  });
  if (!reply) return builtInCoach(input);
  const tokensIn = reply.tokensIn ?? 0;
  const tokensOut = reply.tokensOut ?? 0;
  return {
    text: scrubCode(reply.text),
    source: "llm",
    model: reply.model,
    tokensIn,
    tokensOut,
    costUsd: estimateCostUsd(reply.model, tokensIn, tokensOut),
  };
}
