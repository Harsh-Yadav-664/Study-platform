import type { CheckKind, Tier } from "@/content/roadmap/schema";

/**
 * Timed tests (pure part): what each test is made of, how questions are drawn, how it is scored.
 *
 * - "oa-campus": the shape of a typical campus online assessment: many short concept and
 *   output questions, a little code reading, and two coding problems.
 * - "oa-product": fewer quick questions and more time on harder coding problems.
 * - "cert": the certificate exam for one subject, 40 mixed questions in 45 minutes.
 * The names describe a style only. No company's real test is copied or claimed.
 */

export const EXAM_KINDS = ["oa-campus", "oa-product", "cert"] as const;
export type ExamKind = (typeof EXAM_KINDS)[number];

export type SectionKey = "concepts" | "output" | "review" | "coding" | "mixed";

export interface SectionSpec {
  key: SectionKey;
  /** Check kinds the section draws from; "code" means coding problems from the lesson packs */
  kinds: CheckKind[] | "code";
  count: number;
  minutes: number;
}

export interface Blueprint {
  kind: ExamKind;
  sections: SectionSpec[];
  /** Tiers questions come from, with how much weight each gets */
  tiers: Partial<Record<Tier, number>>;
  /** Coding levels to prefer (1 easy .. 3 interview) */
  codeLevels: (1 | 2 | 3)[];
  /** Pass mark in percent, for certificate exams */
  passPct?: number;
}

export const BLUEPRINTS: Record<ExamKind, Blueprint> = {
  "oa-campus": {
    kind: "oa-campus",
    sections: [
      { key: "concepts", kinds: ["concept", "scenario"], count: 15, minutes: 15 },
      { key: "output", kinds: ["predict", "fill"], count: 10, minutes: 15 },
      { key: "review", kinds: ["review", "order"], count: 5, minutes: 10 },
      { key: "coding", kinds: "code", count: 2, minutes: 20 },
    ],
    tiers: { core: 3, interview: 2 },
    codeLevels: [1, 2],
  },
  "oa-product": {
    kind: "oa-product",
    sections: [
      { key: "concepts", kinds: ["concept", "scenario"], count: 8, minutes: 8 },
      { key: "output", kinds: ["predict", "fill"], count: 8, minutes: 12 },
      { key: "review", kinds: ["review", "order"], count: 6, minutes: 10 },
      { key: "coding", kinds: "code", count: 3, minutes: 45 },
    ],
    tiers: { core: 1, interview: 3, mastery: 1 },
    codeLevels: [2, 3],
  },
  cert: {
    kind: "cert",
    sections: [{ key: "mixed", kinds: ["predict", "concept", "review", "scenario", "fill", "order"], count: 40, minutes: 45 }],
    tiers: { core: 3, interview: 3, mastery: 1 },
    codeLevels: [],
    passPct: 70,
  },
};

export function totalMinutes(b: Blueprint): number {
  return b.sections.reduce((s, x) => s + x.minutes, 0);
}

/** Seconds a submit may arrive after a section's timer ends (network, auto-submit). */
export const SUBMIT_GRACE_S = 45;

export interface CheckCandidate {
  id: string;
  topicId: string;
  stage: number;
  tier: Tier;
  kind: CheckKind;
}

/**
 * Draw `count` checks of the given kinds, spread across as many topics as possible (interleaved),
 * weighted by tier, never the same check twice in one test.
 */
export function drawChecks(
  pool: readonly CheckCandidate[],
  kinds: readonly CheckKind[],
  count: number,
  tiers: Partial<Record<Tier, number>>,
  used: Set<string>,
  rand: () => number
): string[] {
  const ok = pool.filter((c) => kinds.includes(c.kind) && !used.has(c.id) && (tiers[c.tier] ?? 0) > 0);
  // Weighted shuffle (Efraimidis-Spirakis): higher tier weight comes first more often.
  const keyed = ok.map((c) => ({ c, k: Math.pow(rand(), 1 / (tiers[c.tier] ?? 1)) })).sort((a, b) => b.k - a.k);
  const out: string[] = [];
  const perTopic = new Map<string, number>();
  for (let cap = 1; out.length < count && cap <= 50; cap++) {
    for (const { c } of keyed) {
      if (out.length >= count) break;
      if (used.has(c.id) || (perTopic.get(c.topicId) ?? 0) >= cap) continue;
      used.add(c.id);
      perTopic.set(c.topicId, (perTopic.get(c.topicId) ?? 0) + 1);
      out.push(c.id);
    }
  }
  return out;
}

export interface CodeCandidate {
  id: string;
  skillId: string;
  level: 1 | 2 | 3;
}

export function drawCode(pool: readonly CodeCandidate[], count: number, levels: readonly (1 | 2 | 3)[], rand: () => number): string[] {
  const pref = pool.filter((c) => levels.includes(c.level));
  const rest = pool.filter((c) => !levels.includes(c.level));
  const order = [...shuffle(pref, rand), ...shuffle(rest, rand)];
  const out: string[] = [];
  const skills = new Set<string>();
  // One problem per skill where possible, so the coding round tests different ideas.
  for (const pass of [0, 1]) {
    for (const c of order) {
      if (out.length >= count) break;
      if (out.includes(c.id) || (pass === 0 && skills.has(c.skillId))) continue;
      skills.add(c.skillId);
      out.push(c.id);
    }
  }
  return out;
}

function shuffle<T>(arr: readonly T[], rand: () => number): T[] {
  const out = [...arr];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/* ---------------- state and scoring ---------------- */

export interface StoredAnswer {
  choice?: number | null;
  lineIds?: string[];
  code?: string;
  /** null: could not be graded (code checker unavailable) */
  correct: boolean | null;
  /** Arrived after the section's time ran out, so it didn't count */
  late?: boolean;
}

export interface SectionState {
  key: SectionKey;
  minutes: number;
  /** Check ids ("<topic>#c<n>") or, for coding, lesson item ids */
  ids: string[];
  startedAt: string | null;
  submittedAt: string | null;
  answers: Record<string, StoredAnswer>;
}

export interface ExamState {
  sections: SectionState[];
}

/** The section the learner is on: the first one not submitted, or -1 when all are. */
export function currentSection(s: ExamState): number {
  return s.sections.findIndex((x) => !x.submittedAt);
}

/** When a started section's time runs out. */
export function sectionDeadline(sec: SectionState): Date | null {
  return sec.startedAt ? new Date(new Date(sec.startedAt).getTime() + sec.minutes * 60_000) : null;
}

export function isLate(sec: SectionState, now: Date): boolean {
  const end = sectionDeadline(sec);
  return !end || now.getTime() > end.getTime() + SUBMIT_GRACE_S * 1000;
}

export interface AreaLine {
  key: string;
  title: string;
  right: number;
  total: number;
  href: string;
}

export interface ExamReport {
  kind: ExamKind;
  track: string;
  right: number;
  /** Questions that were graded (ungraded coding problems are left out) */
  total: number;
  pct: number;
  sections: { key: SectionKey; right: number; total: number; answered: number; ungraded: number }[];
  /** Weakest areas first */
  areas: AreaLine[];
  minutesUsed: number;
  passed: boolean | null;
  band: CertBand | null;
}

export type CertBand = "distinction" | "merit" | "pass";

export function bandFor(pct: number, passPct: number): CertBand | null {
  if (pct >= 90) return "distinction";
  if (pct >= 80) return "merit";
  if (pct >= passPct) return "pass";
  return null;
}

/**
 * Score a finished test. `areaOf` maps a question id to the area it tests (a roadmap stage
 * or a skill), so the report says where marks were lost.
 */
export function scoreExam(
  kind: ExamKind,
  track: string,
  state: ExamState,
  areaOf: (id: string) => { key: string; title: string; href: string },
  startedAt: Date,
  finishedAt: Date
): ExamReport {
  const bp = BLUEPRINTS[kind];
  const areas = new Map<string, AreaLine>();
  let right = 0;
  let total = 0;
  const sections = state.sections.map((sec) => {
    let r = 0;
    let t = 0;
    let answered = 0;
    let ungraded = 0;
    for (const id of sec.ids) {
      const a = sec.answers[id];
      if (a && !a.late && (a.choice !== undefined || a.lineIds || a.code)) answered++;
      if (a?.correct === null) {
        ungraded++;
        continue;
      }
      const ok = Boolean(a && !a.late && a.correct);
      t++;
      if (ok) r++;
      const ar = areaOf(id);
      const line = areas.get(ar.key) ?? { key: ar.key, title: ar.title, right: 0, total: 0, href: ar.href };
      line.total++;
      if (ok) line.right++;
      areas.set(ar.key, line);
    }
    right += r;
    total += t;
    return { key: sec.key, right: r, total: t, answered, ungraded };
  });
  const pct = total ? Math.round((1000 * right) / total) / 10 : 0;
  const passPct = bp.passPct ?? null;
  const band = passPct !== null ? bandFor(pct, passPct) : null;
  return {
    kind,
    track,
    right,
    total,
    pct,
    sections,
    areas: [...areas.values()].sort((a, b) => a.right / a.total - b.right / b.total || b.total - a.total),
    minutesUsed: Math.max(1, Math.round((finishedAt.getTime() - startedAt.getTime()) / 60_000)),
    passed: passPct !== null ? pct >= passPct : null,
    band,
  };
}

/* ---------------- certificate rules ---------------- */

export const CERT_COOLDOWN_DAYS = 7;
/** Share of the subject's core and interview topics finished before the exam opens */
export const CERT_UNLOCK_SHARE = 0.5;

export interface CertGate {
  open: boolean;
  /** Topics finished / needed to unlock */
  done: number;
  needed: number;
  /** Next attempt allowed from (cooldown), if waiting */
  nextAt: Date | null;
  reason: "ok" | "guest" | "locked" | "cooldown";
}

export function certGate(input: {
  isGuest: boolean;
  topics: readonly { id: string; tier: Tier }[];
  completed: (id: string) => boolean;
  lastFinishedAt: Date | null;
  now: Date;
}): CertGate {
  const pool = input.topics.filter((t) => t.tier !== "mastery");
  const needed = Math.ceil(pool.length * CERT_UNLOCK_SHARE);
  const done = pool.filter((t) => input.completed(t.id)).length;
  const nextAt = input.lastFinishedAt ? new Date(input.lastFinishedAt.getTime() + CERT_COOLDOWN_DAYS * 86_400_000) : null;
  const waiting = nextAt !== null && nextAt.getTime() > input.now.getTime();
  const reason: CertGate["reason"] = input.isGuest ? "guest" : done < needed ? "locked" : waiting ? "cooldown" : "ok";
  return { open: reason === "ok", done, needed, nextAt: waiting ? nextAt : null, reason };
}

/** A certificate id: 12 characters from an alphabet with no look-alikes, easy to read out. */
export function certId(bytes: Uint8Array): string {
  const abc = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  return Array.from(bytes.slice(0, 12), (b) => abc[b % abc.length]).join("");
}
