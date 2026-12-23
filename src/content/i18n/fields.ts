import type { RoadmapCheck, RoadmapStage, RoadmapTopic } from "@/content/roadmap/schema";
import type { Item, PathDef, Skill } from "@/content/schema";

/**
 * Which strings of the teaching content are translated, and under which stable key.
 *
 * Every walk below takes a `tr(key, english, rule)` callback and returns a copy of the
 * content with each translatable string replaced by whatever `tr` returns. Passing a
 * collector lists the fields (scripts/i18n), passing a dictionary lookup localizes them
 * (src/content/i18n/index.ts). One walk for both means the keys can never drift apart.
 *
 * What is never translated: code (snippets, starters, tests, order lines, fill options),
 * predicted outputs, ids, links, YouTube ids. Fenced code inside markdown is protected by
 * the scripts and checked by the validator.
 */

export interface FieldRule {
  /** Markdown with possible fenced code and `inline code`. */
  md?: boolean;
  /** Most UTF-16 code units the screen has room for. */
  max?: number;
  min?: number;
}

export type Tr = (key: string, en: string, rule?: FieldRule) => string;

const MD: FieldRule = { md: true };

/** Has at least three plain words outside `inline code`: a sentence, not code or an output. */
export function isProse(s: string): boolean {
  const words = s.replace(/`[^`]*`/g, " ").match(/[A-Za-z]{2,}/g) ?? [];
  return words.length >= 3;
}

const PROSE_OPTION_KINDS: ReadonlySet<RoadmapCheck["kind"]> = new Set(["concept", "review", "scenario"]);

function mapCheck(base: string, c: RoadmapCheck, tr: Tr): RoadmapCheck {
  return {
    ...c,
    prompt: tr(`${base}.prompt`, c.prompt, MD),
    why: tr(`${base}.why`, c.why, MD),
    options: PROSE_OPTION_KINDS.has(c.kind) ? c.options.map((o, i) => tr(`${base}.o${i}`, o, MD)) : c.options,
  };
}

export function mapTopic(t: RoadmapTopic, tr: Tr): RoadmapTopic {
  const k = (s: string) => `${t.id}.${s}`;
  return {
    ...t,
    title: tr(k("title"), t.title),
    covers: t.covers.map((c, i) => tr(k(`cv${i}`), c, MD)),
    brief: tr(k("brief"), t.brief, MD),
    deep: tr(k("deep"), t.deep, MD),
    interview: t.interview.map((c, i) => ({
      ...c,
      q: tr(k(`q${i}.q`), c.q, MD),
      a: tr(k(`q${i}.a`), c.a, MD),
      twists: c.twists.map((w, j) => tr(k(`q${i}.w${j}`), w, MD)),
    })),
    checks: t.checks.map((c, i) => mapCheck(k(`c${i}`), c, tr)),
    hook: t.hook
      ? { picture: tr(k("hook.picture"), t.hook.picture, MD), remember: tr(k("hook.remember"), t.hook.remember, MD) }
      : t.hook,
    media: t.media.map((m, i) => {
      const mk = (s: string) => k(`m${i}.${s}`);
      if (m.kind === "video") return { ...m, why: tr(mk("why"), m.why, MD) };
      return {
        ...m,
        title: tr(mk("title"), m.title),
        caption: tr(mk("caption"), m.caption, MD),
        boxes: m.boxes.map((b) => ({
          ...b,
          label: isProse(b.label) || /^[A-Za-z][a-z]+( [a-z]+)?$/.test(b.label) ? tr(mk(`${b.id}.label`), b.label, { max: 24 }) : b.label,
          sub: b.sub && /[A-Za-z]{3,}/.test(b.sub) ? tr(mk(`${b.id}.sub`), b.sub, { max: 26 }) : b.sub,
        })),
        arrows: m.arrows.map((a, j) => ({ ...a, label: a.label && /[A-Za-z]{3,}/.test(a.label) ? tr(mk(`a${j}`), a.label, { max: 24 }) : a.label })),
      };
    }),
  };
}

/** Stage title and goal. Topics are mapped separately. */
export function mapStageHead<T extends Pick<RoadmapStage, "id" | "title" | "goal">>(track: string, st: T, tr: Tr): T {
  const k = (s: string) => `stage.${track}.${st.id}.${s}`;
  return { ...st, title: tr(k("title"), st.title), goal: tr(k("goal"), st.goal, MD) };
}

export function mapSkill(s: Skill, tr: Tr): Skill {
  const k = (x: string) => `skill.${s.id}.${x}`;
  return {
    ...s,
    title: tr(k("title"), s.title),
    outcome: tr(k("outcome"), s.outcome, MD),
    why: tr(k("why"), s.why, MD),
    idea: tr(k("idea"), s.idea, MD),
    analogy: tr(k("analogy"), s.analogy, MD),
    trace: {
      ...s.trace,
      title: tr(k("trace.title"), s.trace.title),
      steps: s.trace.steps.map((st, i) => ({
        ...st,
        note: tr(k(`trace.s${i}.note`), st.note, MD),
        vars: Object.fromEntries(
          Object.entries(st.vars).map(([name, v]) => [name, isProse(v) || /\([a-z ]{4,}\)/.test(v) ? tr(k(`trace.s${i}.v.${name}`), v) : v])
        ),
      })),
    },
    interview: s.interview.map((line, i) => tr(k(`iv${i}`), line, MD)),
  };
}

export function mapItem(it: Item, tr: Tr): Item {
  const k = (x: string) => `item.${it.id}.${x}`;
  const base = {
    prompt: tr(k("prompt"), it.prompt, MD),
    explanation: tr(k("explanation"), it.explanation, MD),
    hints: it.hints
      ? (it.hints.map((h, i) => tr(k(`h${i}`), h, MD)) as [string, string, string, string])
      : it.hints,
  };
  switch (it.kind) {
    case "mcq":
      return {
        ...it,
        ...base,
        options: it.options.map((o, i) => (isProse(o) ? tr(k(`o${i}`), o, MD) : o)),
        optionFeedback: it.optionFeedback?.map((f, i) => tr(k(`f${i}`), f, MD)),
      };
    case "order":
      return { ...it, ...base };
    case "code":
      return {
        ...it,
        ...base,
        tests: it.tests.map((tc, i) => (tc.hidden ? tc : { ...tc, name: tr(k(`t${i}`), tc.name) })),
        approaches: it.approaches?.map((a, i) => ({
          ...a,
          name: tr(k(`a${i}.name`), a.name, { max: 60, min: 3 }),
          idea: tr(k(`a${i}.idea`), a.idea, { max: 400, min: 20 }),
        })),
      };
    case "explain":
      return { ...it, ...base, sample: tr(k("sample"), it.sample, MD) };
  }
}

/**
 * Extra Hindi words a written explanation may use, per rubric group. Stored as one
 * comma-separated string per group; the grader adds them to the English words.
 */
export function rubricKeys(it: Item): { key: string; en: string }[] {
  if (it.kind !== "explain") return [];
  return it.rubric.map((g, i) => ({ key: `item.${it.id}.r${i}`, en: g.join(", ") }));
}

export function mapPath(p: PathDef, tr: Tr): PathDef {
  return { ...p, title: tr(`path.${p.id}.title`, p.title), blurb: tr(`path.${p.id}.blurb`, p.blurb, MD) };
}
