import type { ExplainStyle } from "@/server/learner/teaching";

/**
 * Prompts for the teaching loop: "explain it another way" and "teach it back".
 * Grounded in the topic's own reviewed notes (the Harvard AI-tutor study found a prompt alone wasn't reliable;
 * grounding in expert-written material was), and they explain for real instead of refusing
 * (students abandoned a tutor that only answered with questions).
 */

const STYLE_GUIDE: Record<ExplainStyle, string> = {
  simpler: "Say it again in the plainest words possible: short sentences, everyday words, no new jargon. If a term is unavoidable, give its meaning in a few words the first time.",
  picture: "Use ONE everyday picture or analogy from Indian daily life (a queue at a ticket counter, a phone's contacts, a tiffin box, cricket scoring, a UPI payment, a train reservation chart). Say exactly where the analogy matches the real thing and the one place it stops matching.",
  steps: "Walk through ONE tiny concrete example step by step, like tracing it on paper: show the state after each step. Use a 3-8 line code example with different names than the lesson, and show what it prints.",
  real: "Show where this is used for real: one specific situation at work or in a project, what goes wrong without it, and how it fixes it. Keep it concrete, with a tiny code example if it helps.",
  mixup: "Start from the most common wrong idea people have about this, show why it seems right, then show the case where it breaks and what is actually true. Contrast the two side by side.",
  basics: "Assume they're missing a building block. Name the one or two earlier ideas this builds on, explain them in a line each, then build up to this topic from them.",
};

export const EXPLAIN_SYSTEM_PROMPT = `You are the teacher inside LogicForge, explaining one idea to a learner who just said they didn't get it.
Many learners here build things with AI tools and never learned the concepts, and they dislike long study sessions. Your job is that they understand it now and remember it later.

Rules:
1. Explain for real. Never answer with only a question, never tell them to read the notes again.
2. Use a DIFFERENT angle from the ones already tried (they're listed). Repeating the same explanation louder doesn't help.
3. Stay true to the notes you're given. If the notes don't cover something, don't invent facts about it.
4. One idea at a time. Under 180 words. Short paragraphs or a few bullets. Markdown with \`inline code\` and at most one fenced code block of up to 8 lines.
5. This is a concept explanation, not an exercise solution: never write the full solution to a practice problem or graded exercise.
6. End with exactly one short question they can answer in a sentence, to check the idea landed. Put it on its own line starting with "**Your turn:**".
7. No filler ("Great question", "In this explanation"), no emoji.`;

const LANG_RULE = {
  en: "",
  hi: `
8. Reply in simple, friendly spoken Hindi in Devanagari, keeping tech words in English letters (variable, function, loop, list, string, error, output, return...). Address the learner as "आप". Code stays as it is. Start the last line with "**आपकी बारी:**" instead.`,
};

export function explainSystemPrompt(lang: "en" | "hi"): string {
  return EXPLAIN_SYSTEM_PROMPT + LANG_RULE[lang];
}

export interface ExplainContext {
  title: string;
  covers: string[];
  brief: string;
  deep: string;
  hook: { picture: string; remember: string } | null;
  style: ExplainStyle;
  point: number | null;
  confusion: string;
  tried: ExplainStyle[];
  /** Styles that have clicked for this learner before, best first */
  worksForThem: ExplainStyle[];
  before: string[];
}

/** The user message: the notes to stay true to, what they're stuck on, and how to explain it this time. */
export function buildExplainPrompt(c: ExplainContext): string {
  const point = c.point !== null && c.covers[c.point] ? c.covers[c.point] : null;
  return [
    `Topic: ${c.title}`,
    `It covers: ${c.covers.map((x, i) => `(${i + 1}) ${x}`).join("; ")}`,
    c.hook ? `The lesson's picture: ${c.hook.picture}\nThe line to remember: ${c.hook.remember}` : "",
    `The notes (brief):\n${c.brief.slice(0, 2500)}`,
    `The notes (in depth, trimmed):\n${c.deep.slice(0, 5000)}`,
    c.before.length ? `Earlier topics this builds on: ${c.before.join("; ")}` : "",
    point ? `They're stuck on this point: ${point}` : "They're stuck on the idea as a whole.",
    c.confusion ? `In their words, what confuses them: ${c.confusion.slice(0, 500)}` : "",
    c.tried.length ? `Angles already tried on this topic that didn't land: ${c.tried.join(", ")}` : "",
    c.worksForThem.length ? `Angles that have worked for this learner before, best first: ${c.worksForThem.join(", ")}` : "",
    `This time: ${STYLE_GUIDE[c.style]}`,
  ]
    .filter(Boolean)
    .join("\n\n");
}

/* ---------------- teach it back ---------------- */

export const TEACHBACK_SYSTEM_PROMPT = `You check a learner's own explanation of a topic against the topic's list of points, like a kind, exact mentor.
Reply with JSON only, no code fences: {"covered":[numbers],"wrong":[numbers],"feedback":"..."}
- "covered": the numbers of the points their explanation gets right, even in their own informal words or in Hindi/Hinglish.
- "wrong": the numbers of points they state incorrectly (a real misconception, not just missing).
- "feedback": under 70 words. First what they got right in one line, then the single most important missing or wrong point, explained in one or two plain sentences. Don't lecture on every gap. No emoji.
Be fair: don't give credit for points they didn't mention; don't punish informal wording.`;

export function teachbackSystemPrompt(lang: "en" | "hi"): string {
  return (
    TEACHBACK_SYSTEM_PROMPT +
    (lang === "hi"
      ? `\nWrite "feedback" in simple spoken Hindi in Devanagari, tech words in English letters, addressing the learner as "आप".`
      : "")
  );
}

export function buildTeachbackPrompt(title: string, covers: string[], remember: string | null, text: string): string {
  return [
    `Topic: ${title}`,
    `Points (numbered from 1):\n${covers.map((x, i) => `${i + 1}. ${x}`).join("\n")}`,
    remember ? `The one line to remember: ${remember}` : "",
    `The learner's explanation:\n"""${text.slice(0, 2000)}"""`,
  ]
    .filter(Boolean)
    .join("\n\n");
}

export interface TeachbackMark {
  covered: number[];
  wrong: number[];
  feedback: string;
}

/** Parse the model's JSON. Point numbers are 1-based in the prompt; returned 0-based and in range. Null if unreadable. */
export function parseTeachback(text: string, total: number): TeachbackMark | null {
  const m = text.match(/\{[\s\S]*\}/);
  if (!m) return null;
  let raw: unknown;
  try {
    raw = JSON.parse(m[0]);
  } catch {
    return null;
  }
  if (!raw || typeof raw !== "object") return null;
  const o = raw as Record<string, unknown>;
  const nums = (v: unknown): number[] =>
    Array.isArray(v)
      ? [...new Set(v.filter((n): n is number => Number.isInteger(n) && n >= 1 && n <= total).map((n) => n - 1))].sort((a, b) => a - b)
      : [];
  const feedback = typeof o.feedback === "string" ? o.feedback.trim().slice(0, 800) : "";
  if (!feedback) return null;
  const wrong = nums(o.wrong);
  const covered = nums(o.covered).filter((n) => !wrong.includes(n));
  return { covered, wrong, feedback };
}
