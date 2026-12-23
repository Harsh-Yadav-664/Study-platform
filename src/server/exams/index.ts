import { randomBytes, randomUUID } from "node:crypto";
import { and, desc, eq, isNotNull, isNull } from "drizzle-orm";
import { allTopics, checkId, getCheck, hasRoadmap, type TopicWithStage } from "@/content/roadmap";
import { getItem, getItemsForSkill, getSkill, skillsInPath } from "@/content/registry";
import type { PathId } from "@/content/schema";
import { getTrack, TRACKS, type TrackId } from "@/content/tracks";
import { seededRandom } from "@/lib/rand";
import { getDb } from "@/server/db";
import { certificates, exams } from "@/server/db/schema";
import { gradeItem } from "@/server/grading";
import { judgeMode } from "@/server/judge";
import { gradeOrder, orderIndices, toPublicCheck, type PublicCheck } from "@/server/roadmap";
import * as rs from "@/server/learner/roadmapStore";
import {
  BLUEPRINTS,
  certGate,
  certId,
  currentSection,
  drawChecks,
  drawCode,
  isLate,
  scoreExam,
  sectionDeadline,
  totalMinutes,
  type CertGate,
  type CheckCandidate,
  type CodeCandidate,
  type ExamKind,
  type ExamReport,
  type ExamState,
  type SectionKey,
  type StoredAnswer,
} from "./engine";

export type ExamRow = typeof exams.$inferSelect;

/* ---------------- question pools ---------------- */

function checkPool(track: TrackId): CheckCandidate[] {
  return allTopics(track).flatMap((t) =>
    t.checks.map((c, i) => ({ id: checkId(t.id, i), topicId: t.id, stage: t.stage, tier: t.tier, kind: c.kind }))
  );
}

/** Coding problems for a subject: the write, transfer and check exercises of its lesson paths (DSA too for Python). */
function codePaths(track: TrackId): PathId[] {
  const own = TRACKS.find((x) => x.id === track)?.paths ?? [];
  return track === "python" ? [...own, "dsa-python"] : own;
}

function codePool(track: TrackId): CodeCandidate[] {
  return codePaths(track).flatMap((p) =>
    skillsInPath(p).flatMap((s) =>
      getItemsForSkill(s.id)
        .filter((it) => it.kind === "code" && (it.role === "write" || it.role === "transfer" || it.role === "check"))
        .map((it) => ({ id: it.id, skillId: s.id, level: it.level }))
    )
  );
}

export function buildExamState(kind: ExamKind, track: TrackId, seed: string): ExamState {
  const bp = BLUEPRINTS[kind];
  const rand = seededRandom(seed);
  const used = new Set<string>();
  const pool = checkPool(track);
  const code = codePool(track);
  return {
    sections: bp.sections
      .map((sec) => ({
        key: sec.key,
        minutes: sec.minutes,
        ids: sec.kinds === "code" ? drawCode(code, sec.count, bp.codeLevels, rand) : drawChecks(pool, sec.kinds, sec.count, bp.tiers, used, rand),
        startedAt: null,
        submittedAt: null,
        answers: {},
      }))
      .filter((s) => s.ids.length > 0),
  };
}

/* ---------------- store ---------------- */

export async function getExam(userId: string, id: string): Promise<ExamRow | null> {
  const db = await getDb();
  const [r] = await db.select().from(exams).where(and(eq(exams.id, id), eq(exams.userId, userId))).limit(1);
  return r ?? null;
}

async function openExam(userId: string): Promise<ExamRow | null> {
  const db = await getDb();
  const [r] = await db
    .select()
    .from(exams)
    .where(and(eq(exams.userId, userId), isNull(exams.finishedAt)))
    .orderBy(desc(exams.startedAt))
    .limit(1);
  return r ?? null;
}

export async function listExams(userId: string, limit = 20): Promise<ExamRow[]> {
  const db = await getDb();
  return db.select().from(exams).where(eq(exams.userId, userId)).orderBy(desc(exams.startedAt)).limit(limit);
}

async function saveState(id: string, state: ExamState) {
  const db = await getDb();
  await db.update(exams).set({ state: state as unknown as Record<string, unknown> }).where(eq(exams.id, id));
}

function stateOf(row: ExamRow): ExamState {
  return row.state as unknown as ExamState;
}

/* ---------------- certificate gate ---------------- */

async function lastCertFinish(userId: string, track: TrackId): Promise<Date | null> {
  const db = await getDb();
  const [r] = await db
    .select({ at: exams.finishedAt })
    .from(exams)
    .where(and(eq(exams.userId, userId), eq(exams.kind, "cert"), eq(exams.track, track), isNotNull(exams.finishedAt)))
    .orderBy(desc(exams.finishedAt))
    .limit(1);
  return r?.at ?? null;
}

export async function certGateFor(userId: string, isGuest: boolean, track: TrackId, now = new Date()): Promise<CertGate> {
  const [progress, last] = await Promise.all([rs.getTopicProgress(userId), lastCertFinish(userId, track)]);
  return certGate({
    isGuest,
    topics: allTopics(track),
    completed: (id) => Boolean(progress.get(id)?.completedAt),
    lastFinishedAt: last,
    now,
  });
}

/* ---------------- flow ---------------- */

export class ExamRule extends Error {}

/** Start a test, or return the one still open (one at a time, so a timer can't be dodged by starting another). */
export async function startExam(user: { id: string; isAnonymous?: boolean | null }, kind: ExamKind, track: TrackId): Promise<string> {
  if (!hasRoadmap(track)) throw new ExamRule("That subject has no questions yet.");
  const open = await openExam(user.id);
  if (open) {
    if (Date.now() < open.endsAt.getTime()) return open.id;
    await finishExam(user.id, open.id);
  }
  if (kind === "cert") {
    const gate = await certGateFor(user.id, Boolean(user.isAnonymous), track);
    if (!gate.open) throw new ExamRule(gate.reason);
  }
  const id = randomUUID();
  const state = buildExamState(kind, track, id);
  if (state.sections.length === 0) throw new ExamRule("Not enough questions for this test yet.");
  const minutes = state.sections.reduce((s, x) => s + x.minutes, 0);
  const db = await getDb();
  // The whole test must end by here even if sections are opened late (each section also has its own timer).
  const endsAt = new Date(Date.now() + (minutes + 30) * 60_000);
  await db.insert(exams).values({ id, userId: user.id, kind, track, state: state as unknown as Record<string, unknown>, endsAt });
  return id;
}

export type ExamQuestion =
  | { type: "check"; check: PublicCheck }
  | {
      type: "code";
      id: string;
      prompt: string;
      starter: string;
      visibleTests: { name: string; code: string }[];
      hiddenTestCount: number;
      needsNumpy: boolean;
      title: string;
    };

function publicQuestion(id: string, rand: () => number): ExamQuestion | null {
  const found = getCheck(id);
  if (found) return { type: "check", check: toPublicCheck(id, found.check, rand) };
  const item = getItem(id);
  if (item?.kind === "code")
    return {
      type: "code",
      id,
      prompt: item.prompt,
      starter: item.starter,
      visibleTests: item.tests.filter((t) => !t.hidden).map((t) => ({ name: t.name, code: t.code })),
      hiddenTestCount: item.tests.filter((t) => t.hidden).length,
      needsNumpy: Boolean(item.needsNumpy),
      title: getSkill(item.skillId)?.title ?? "",
    };
  return null;
}

export interface ExamView {
  id: string;
  kind: ExamKind;
  track: TrackId;
  trackTitle: string;
  finished: boolean;
  report: ExamReport | null;
  sections: { key: SectionKey; minutes: number; count: number; submitted: boolean }[];
  current: number;
  /** The current section, once opened */
  open: {
    index: number;
    endsAt: string;
    questions: ExamQuestion[];
  } | null;
  judge: ReturnType<typeof judgeMode>;
  certificateId: string | null;
}

export async function getExamView(userId: string, id: string): Promise<ExamView | null> {
  let row = await getExam(userId, id);
  if (!row) return null;
  // Past the test's end: score whatever is there.
  if (!row.finishedAt && Date.now() > row.endsAt.getTime()) {
    await finishExam(userId, id);
    row = (await getExam(userId, id))!;
  }
  const state = stateOf(row);
  const current = currentSection(state);
  const sec = current >= 0 ? state.sections[current] : null;
  let open: ExamView["open"] = null;
  if (sec?.startedAt && !row.finishedAt) {
    const rand = seededRandom(`${row.id}:${current}`);
    open = {
      index: current,
      endsAt: sectionDeadline(sec)!.toISOString(),
      questions: sec.ids.flatMap((qid) => publicQuestion(qid, rand) ?? []),
    };
  }
  let certificateId: string | null = null;
  if (row.kind === "cert" && row.passed) {
    const db = await getDb();
    const [c] = await db.select({ id: certificates.id }).from(certificates).where(eq(certificates.examId, row.id)).limit(1);
    certificateId = c?.id ?? null;
  }
  return {
    id: row.id,
    kind: row.kind as ExamKind,
    track: row.track as TrackId,
    trackTitle: getTrack(row.track as TrackId).title,
    finished: Boolean(row.finishedAt),
    report: (row.report as unknown as ExamReport) ?? null,
    sections: state.sections.map((s) => ({ key: s.key, minutes: s.minutes, count: s.ids.length, submitted: Boolean(s.submittedAt) })),
    current,
    open,
    judge: judgeMode(),
    certificateId,
  };
}

/** Start the current section's timer (once). */
export async function openSection(userId: string, id: string, index: number): Promise<void> {
  const row = await getExam(userId, id);
  if (!row || row.finishedAt) throw new ExamRule("This test has ended.");
  const state = stateOf(row);
  if (currentSection(state) !== index) throw new ExamRule("That section isn't open.");
  const sec = state.sections[index];
  if (!sec.startedAt) {
    sec.startedAt = new Date().toISOString();
    await saveState(id, state);
  }
}

export interface SubmittedAnswer {
  id: string;
  choice?: number | null;
  lineIds?: string[];
  code?: string;
}

/** Grade one answer on the server. Code problems run their hidden tests; null when they can't be run. */
async function grade(a: SubmittedAnswer, requestHost: string | null): Promise<StoredAnswer> {
  const found = getCheck(a.id);
  if (found) {
    const c = found.check;
    if (c.kind === "order") {
      if (!a.lineIds) return { correct: false };
      const idx = orderIndices(a.id, c.options.length, a.lineIds);
      return { lineIds: a.lineIds, correct: idx ? gradeOrder(c.options, idx) : false };
    }
    if (a.choice === undefined || a.choice === null) return { choice: null, correct: false };
    return { choice: a.choice, correct: a.choice === c.answer };
  }
  const item = getItem(a.id);
  if (item?.kind === "code") {
    const code = (a.code ?? "").slice(0, 20_000);
    if (!code.trim() || code.trim() === item.starter.trim()) return { code, correct: false };
    if (judgeMode() === "off") return { code, correct: null };
    const g = await gradeItem(item, { kind: "code", code }, { requestHost });
    if (g.judge === "unavailable" || g.judge === "crash") return { code, correct: null };
    return { code, correct: g.correct };
  }
  return { correct: false };
}

/** Submit the current section. Answers that arrive after its timer (plus a short grace) don't count. */
export async function submitSection(
  userId: string,
  id: string,
  index: number,
  answers: SubmittedAnswer[],
  requestHost: string | null
): Promise<{ finished: boolean }> {
  const row = await getExam(userId, id);
  if (!row || row.finishedAt) throw new ExamRule("This test has ended.");
  const state = stateOf(row);
  if (currentSection(state) !== index) throw new ExamRule("That section was already submitted.");
  const sec = state.sections[index];
  if (!sec.startedAt) throw new ExamRule("Open the section first.");
  const now = new Date();
  const late = isLate(sec, now) || now.getTime() > row.endsAt.getTime();
  const allowed = new Set(sec.ids);
  for (const a of answers) {
    if (!allowed.has(a.id)) continue;
    const g = late ? { correct: false, late: true } : await grade(a, requestHost);
    sec.answers[a.id] = g;
  }
  sec.submittedAt = now.toISOString();
  await saveState(id, state);
  if (currentSection(state) === -1) {
    await finishExam(userId, id);
    return { finished: true };
  }
  return { finished: false };
}

function areaFor(id: string): { key: string; title: string; href: string } {
  const found = getCheck(id);
  if (found) {
    const t: TopicWithStage = found.topic;
    return { key: `stage-${t.track}-${t.stage}`, title: t.stageTitle, href: `/roadmap/${t.id}` };
  }
  const item = getItem(id);
  const skill = item ? getSkill(item.skillId) : undefined;
  return { key: `skill-${skill?.id ?? "?"}`, title: skill?.title ?? id, href: skill ? `/learn/${skill.id}` : "/practice" };
}

/** Score the test and, for a passed certificate exam, issue the certificate. Safe to call twice. */
export async function finishExam(userId: string, id: string): Promise<ExamReport | null> {
  const row = await getExam(userId, id);
  if (!row) return null;
  if (row.finishedAt && row.report) return row.report as unknown as ExamReport;
  const now = new Date();
  const finishedAt = new Date(Math.min(now.getTime(), row.endsAt.getTime()));
  const state = stateOf(row);
  for (const s of state.sections) if (!s.submittedAt) s.submittedAt = finishedAt.toISOString();
  const report = scoreExam(row.kind as ExamKind, row.track, state, areaFor, row.startedAt, finishedAt);
  const db = await getDb();
  await db
    .update(exams)
    .set({
      state: state as unknown as Record<string, unknown>,
      finishedAt,
      scorePct: report.pct,
      passed: report.passed,
      report: report as unknown as Record<string, unknown>,
    })
    .where(eq(exams.id, id));
  return report;
}

/** Issue the certificate for a passed exam (once). Name is the account name at the time. */
export async function issueCertificate(user: { id: string; name: string }, examId: string): Promise<string | null> {
  const row = await getExam(user.id, examId);
  if (!row || row.kind !== "cert" || !row.passed) return null;
  const report = row.report as unknown as ExamReport;
  const db = await getDb();
  const [have] = await db.select({ id: certificates.id }).from(certificates).where(eq(certificates.examId, examId)).limit(1);
  if (have) return have.id;
  const cid = certId(randomBytes(12));
  await db.insert(certificates).values({
    id: cid,
    userId: user.id,
    examId,
    track: row.track,
    name: user.name.slice(0, 80),
    band: report.band ?? "pass",
    scorePct: report.pct,
  });
  return cid;
}

export type CertificateRow = typeof certificates.$inferSelect;

/** The public record behind a verify link: only what the page shows. */
export async function getCertificate(id: string): Promise<CertificateRow | null> {
  if (!/^[A-Z2-9]{12}$/.test(id)) return null;
  const db = await getDb();
  const [r] = await db.select().from(certificates).where(eq(certificates.id, id)).limit(1);
  return r ?? null;
}

export async function myCertificates(userId: string): Promise<CertificateRow[]> {
  const db = await getDb();
  return db.select().from(certificates).where(eq(certificates.userId, userId)).orderBy(desc(certificates.issuedAt));
}

export { BLUEPRINTS, totalMinutes };
