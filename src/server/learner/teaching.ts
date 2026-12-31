/**
 * The teaching loop's pure logic: which way to explain next, what has worked for this learner,
 * and the built-in explanations used when no AI model is set up.
 *
 * Research behind it (docs/TEACHING.md): learners understand more when a tutor re-explains in a
 * different way instead of repeating (worked examples, concrete pictures first, contrast with the
 * common mistake), and matching a self-declared "learning style" doesn't help. So LogicForge
 * adapts to what actually clicked for each learner, counted topic by topic.
 */

export const EXPLAIN_STYLES = ["simpler", "picture", "steps", "real", "mixup", "basics"] as const;
export type ExplainStyle = (typeof EXPLAIN_STYLES)[number];

/** How each style reads in a prompt to the AI coach. */
export const EXPLAIN_STYLE_WORDS: Record<ExplainStyle, string> = {
  simpler: "plain, simple words",
  picture: "an everyday picture or analogy",
  steps: "a tiny example traced step by step",
  real: "a real use at work or in a project",
  mixup: "contrasting the common mistake with what's true",
  basics: "going back to the building blocks first",
};

export function isExplainStyle(x: unknown): x is ExplainStyle {
  return typeof x === "string" && (EXPLAIN_STYLES as readonly string[]).includes(x);
}

export interface StyleStat {
  style: ExplainStyle;
  tried: number;
  clicked: number;
}

/** Per-style counts from the learner's rated explanations (unrated ones don't count). */
export function styleStats(events: { style: string; clicked: boolean | null }[]): StyleStat[] {
  const by = new Map<ExplainStyle, StyleStat>(EXPLAIN_STYLES.map((s) => [s, { style: s, tried: 0, clicked: 0 }]));
  for (const e of events) {
    if (e.clicked === null || !isExplainStyle(e.style)) continue;
    const s = by.get(e.style)!;
    s.tried++;
    if (e.clicked) s.clicked++;
  }
  return [...by.values()];
}

/** How likely a style is to click for this learner, smoothed so one lucky try doesn't decide (Laplace). */
export function styleScore(s: StyleStat): number {
  return (s.clicked + 1) / (s.tried + 2);
}

/** Styles, best for this learner first; untried ones keep the default order among equals. */
export function rankStyles(stats: StyleStat[]): ExplainStyle[] {
  const order = new Map(EXPLAIN_STYLES.map((s, i) => [s, i]));
  return [...stats]
    .sort((a, b) => styleScore(b) - styleScore(a) || order.get(a.style)! - order.get(b.style)!)
    .map((s) => s.style);
}

/**
 * The way to explain next: the best-ranked style not tried on this topic yet.
 * When every style has been tried, start again from the best one.
 */
export function nextStyle(stats: StyleStat[], triedHere: readonly string[]): ExplainStyle {
  const ranked = rankStyles(stats);
  return ranked.find((s) => !triedHere.includes(s)) ?? ranked[0];
}

/** The style that has clearly worked for this learner (at least 2 rated tries and at least half clicked). */
export function provenStyle(stats: StyleStat[]): StyleStat | null {
  const good = stats.filter((s) => s.tried >= 2 && s.clicked / s.tried >= 0.5);
  if (good.length === 0) return null;
  return good.sort((a, b) => styleScore(b) - styleScore(a))[0];
}

/** After this many "still not" answers on one topic, the learner is pointed back to what the topic builds on. */
export const STUCK_AFTER = 2;

/** The learner is stuck on this topic: suggest the earlier topics and a human-style chat with the coach. */
export function isStuck(notClickedHere: number): boolean {
  return notClickedHere >= STUCK_AFTER;
}

/** A teach-back that covered under this share of the points marks the topic shaky. */
export const TEACHBACK_PASS = 0.6;

export function teachbackPassed(covered: number, total: number): boolean {
  return total > 0 && covered / total >= TEACHBACK_PASS;
}

/* ---------------- matching a picked point to the notes ---------------- */

const STOP = new Set(
  "the and for with that this from are you your can not but its it's into than then them they what when which while will have has was were how why use using used also only just one two more most such each any all"
    .split(" ")
);

/** Words and code names in a text, for matching a picked point to bullets, passages and questions. */
export function keywords(text: string): Set<string> {
  const out = new Set<string>();
  for (const m of text.toLowerCase().matchAll(/[a-z_][a-z0-9_.]*|[\u0900-\u097f]+/g)) {
    const w = m[0].replace(/\.+$/, "");
    if (w.length >= 3 && !STOP.has(w)) out.add(w);
    for (const part of w.split(/[._]/)) if (part.length >= 3 && !STOP.has(part)) out.add(part);
  }
  return out;
}

export function overlap(a: Set<string>, text: string): number {
  let n = 0;
  for (const w of keywords(text)) if (a.has(w)) n++;
  return n;
}

/**
 * The items most related to the point, best first (ties keep their order). Shared words are weighted by how
 * rare they are among the items (IDF), so "KeyError" counts for much more than "dict" in a topic about dicts.
 * Items with no real overlap are dropped.
 */
export function mostRelated<T>(point: string, items: readonly T[], text: (x: T) => string, max: number): T[] {
  const k = keywords(point);
  const sets = items.map((x) => keywords(text(x)));
  const n = Math.max(1, items.length);
  const idf = (w: string) => Math.log((n + 1) / (1 + sets.filter((s) => s.has(w)).length));
  return items
    .map((x, i) => {
      let score = 0;
      for (const w of k) if (sets[i].has(w)) score += Math.max(0.15, idf(w));
      return { x, i, score };
    })
    .filter((r) => r.score >= 0.5)
    .sort((a, b) => b.score - a.score || a.i - b.i)
    .slice(0, max)
    .map((r) => r.x);
}

/** The brief's bullets (without the trap line). */
export function briefBullets(brief: string): string[] {
  return brief
    .split("\n")
    .filter((l) => /^\s*-\s+/.test(l) && !/\*\*(Trap|जाल)/i.test(l))
    .map((l) => l.replace(/^\s*-\s+/, "").trim());
}

/** Paragraphs of a markdown text, never splitting a fenced code block. */
function paragraphs(text: string): string[] {
  const out: string[] = [];
  let cur: string[] = [];
  let inFence = false;
  for (const line of text.split("\n")) {
    if (line.trim().startsWith("```")) inFence = !inFence;
    if (!inFence && line.trim() === "") {
      if (cur.length) out.push(cur.join("\n").trim());
      cur = [];
    } else cur.push(line);
  }
  if (cur.length) out.push(cur.join("\n").trim());
  return out.filter(Boolean);
}

/**
 * The in-depth notes split into passages: each ### section (with its code) when it's short,
 * otherwise its paragraphs, a code block kept with the text around it.
 */
export function deepPassages(deep: string, maxLen = 1100): string[] {
  const out: string[] = [];
  const sections = deep.split(/^(?=#{2,4}\s)/m);
  for (const sec of sections) {
    const m = sec.match(/^#{2,4}\s+(.+)\n/);
    const title = m ? m[1].trim() : null;
    const body = (m ? sec.slice(m[0].length) : sec).trim();
    if (!body) continue;
    if (body.length <= maxLen) {
      out.push(title ? `*${title}*\n\n${body}` : body);
      continue;
    }
    let chunk = "";
    for (const para of paragraphs(body)) {
      if (chunk && chunk.length + para.length > maxLen) {
        out.push(chunk);
        chunk = "";
      }
      chunk = chunk ? `${chunk}\n\n${para}` : para;
    }
    if (chunk) out.push(chunk);
  }
  return out.filter((p) => (p.match(/```/g) ?? []).length % 2 === 0 && p.length <= maxLen * 1.6);
}

/* ---------------- built-in explanations (no AI) ---------------- */

export interface WorkedCheck {
  kind: string;
  prompt: string;
  code: string | null;
  answer: string;
  why: string;
  lang: string;
}

export interface BuiltInInput {
  style: ExplainStyle;
  title: string;
  brief: string;
  /** The in-depth notes: the passage about the picked point comes from here */
  deep: string;
  covers: string[];
  point: number | null;
  hook: { picture: string; remember: string } | null;
  /** Interview cards: one that answers the picked point is shown when it fits */
  cards: { q: string; a: string }[];
  uses: { where: string[]; tryIt: string } | null;
  /** Earlier topics this one builds on, nearest first */
  before: { id: string; title: string; remember: string | null }[];
  /** A worked question of the right kind for the style, already chosen (never one from this visit's quick check) */
  worked: WorkedCheck | null;
  words: BuiltInWords;
}

/** The framing words, in the learner's language. */
export interface BuiltInWords {
  focusOn: string;
  inShort: string;
  picture: string;
  remember: string;
  walkThrough: string;
  answerIs: string;
  why: string;
  realUses: string;
  tryIt: string;
  trap: string;
  commonMixup: string;
  builds: string;
  noneBefore: string;
  fromDeep: string;
  askedAs: string;
}

/** The brief view's "Trap:" bullet, if it has one. */
export function trapLine(brief: string): string | null {
  const line = brief.split("\n").find((l) => /\*\*(Trap|ध्यान दें|जाल)[^*]*:?\*\*/i.test(l) || /\*\*Trap:\*\*/.test(l));
  return line ? line.replace(/^\s*-\s*/, "").trim() : null;
}

function codeBlock(code: string, lang: string): string {
  return "```" + lang + "\n" + code.trim() + "\n```";
}

function workedBlock(w: WorkedCheck, words: BuiltInWords): string {
  const parts = [w.prompt];
  if (w.code) parts.push(codeBlock(w.code, w.lang));
  parts.push(`**${words.answerIs}** ${w.answer.includes("\n") ? "\n\n" + codeBlock(w.answer, "text") : w.answer}`);
  parts.push(`**${words.why}** ${w.why}`);
  return parts.join("\n\n");
}

/**
 * An explanation built from the topic's own reviewed content, in a different shape for each style.
 * Every style always returns something real (never "ask someone else").
 */
export function builtInExplanation(x: BuiltInInput): string {
  const w = x.words;
  const out: string[] = [];
  const point = x.point !== null && x.covers[x.point] ? x.covers[x.point] : null;
  // What to match against: the picked point, or the topic as a whole (its title and remember line).
  const about = point ?? `${x.title} ${x.hook?.remember ?? ""}`;
  const bullets = briefBullets(x.brief);
  const related = mostRelated(about, bullets, (b) => b, 3);
  const focused = (related.length ? related : bullets.slice(0, 3)).map((b) => `- ${b}`).join("\n");
  const passage = point ? mostRelated(point, deepPassages(x.deep), (p) => p, 1)[0] : undefined;
  const card = point ? mostRelated(point, x.cards, (c) => `${c.q} ${c.a}`, 1)[0] : undefined;
  if (point) out.push(`**${w.focusOn}** ${point}`);

  switch (x.style) {
    case "simpler":
      out.push(`**${w.inShort}**\n\n${focused}`);
      if (card) out.push(`**${w.askedAs}** ${card.q}\n\n${card.a}`);
      if (x.hook) out.push(`**${w.remember}** ${x.hook.remember}`);
      break;
    case "picture":
      if (x.hook) out.push(`**${w.picture}** ${x.hook.picture}`);
      out.push(focused);
      if (x.hook) out.push(`**${w.remember}** ${x.hook.remember}`);
      break;
    case "steps":
      if (x.worked) out.push(`**${w.walkThrough}**`, workedBlock(x.worked, w));
      else if (passage) out.push(`**${w.fromDeep}**\n\n${passage}`);
      else out.push(`**${w.inShort}**\n\n${focused}`);
      break;
    case "real":
      if (x.uses) out.push(`**${w.realUses}**\n\n${x.uses.where.map((u) => `- ${u}`).join("\n")}`);
      if (x.worked) out.push(workedBlock(x.worked, w));
      if (x.uses) out.push(`**${w.tryIt}** ${x.uses.tryIt}`);
      if (!x.uses && !x.worked) out.push(`**${w.inShort}**\n\n${focused}`);
      break;
    case "mixup": {
      const trap = trapLine(x.brief);
      if (trap) out.push(`**${w.trap}** ${trap.replace(/\*\*[^*]+\*\*\s*/, "")}`);
      if (x.worked) out.push(`**${w.commonMixup}**`, workedBlock(x.worked, w));
      if (!trap && !x.worked) out.push(`**${w.inShort}**\n\n${focused}`);
      break;
    }
    case "basics":
      if (x.before.length === 0) out.push(w.noneBefore, `**${w.inShort}**\n\n${focused}`);
      else
        out.push(
          `**${w.builds}**\n\n${x.before
            .map((b) => `- [${b.title}](/roadmap/${b.id})${b.remember ? `: ${b.remember}` : ""}`)
            .join("\n")}`
        );
      if (x.hook) out.push(`**${w.remember}** ${x.hook.remember}`);
      break;
  }
  // The in-depth passage on the picked point: new to someone who read the short notes.
  if (passage && x.style !== "steps" && x.style !== "basics") out.push(`**${w.fromDeep}**\n\n${passage}`);
  return out.join("\n\n");
}

/** Which kinds of worked question suit each style (the first match wins). */
export const WORKED_KINDS: Record<ExplainStyle, readonly string[]> = {
  simpler: [],
  picture: [],
  steps: ["predict", "fill", "concept"],
  real: ["scenario"],
  mixup: ["review", "predict", "concept"],
  basics: [],
};

/**
 * Pick the worked question for a style: the first preferred kind that has a check outside the
 * excluded ids (this visit's quick check), rotating with `turn` so a second try shows a new one.
 */
export function pickWorked<T extends { id: string; kind: string; prompt?: string; code?: string | null; why?: string }>(
  style: ExplainStyle,
  checks: readonly T[],
  exclude: readonly string[],
  turn = 0,
  point: string | null = null
): T | null {
  for (const kind of WORKED_KINDS[style]) {
    let pool = checks.filter((c) => c.kind === kind && !exclude.includes(c.id));
    // Questions about the picked point first.
    if (point) {
      const related = mostRelated(point, pool, (c) => `${c.prompt ?? ""} ${c.code ?? ""} ${c.why ?? ""}`, pool.length);
      if (related.length) pool = related;
    }
    if (pool.length) return pool[turn % pool.length];
  }
  return null;
}

/** A micro-check after an explanation: a multiple-choice question outside the excluded ids. */
export function pickFollowUp<T extends { id: string; kind: string }>(checks: readonly T[], exclude: readonly string[], turn = 0): T | null {
  const pool = checks.filter((c) => c.kind !== "order" && !exclude.includes(c.id));
  return pool.length ? pool[turn % pool.length] : null;
}
