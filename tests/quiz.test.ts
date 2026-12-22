import { beforeEach, describe, expect, it, vi } from "vitest";
import { allTopics, getCheck, stages } from "@/content/roadmap";

vi.mock("@/server/learner/roadmapStore", async (importOriginal) => {
  const orig = await importOriginal<typeof import("@/server/learner/roadmapStore")>();
  return { ...orig, getTopicProgress: vi.fn(), getStudyPlan: vi.fn() };
});
vi.mock("@/server/learner/store", async (importOriginal) => {
  const orig = await importOriginal<typeof import("@/server/learner/store")>();
  return { ...orig, attemptCountsByItem: vi.fn() };
});

import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { buildQuiz, getQuiz, spreadOut, type QuizProgress } from "@/server/quiz";

type Row = Awaited<ReturnType<typeof rs.getTopicProgress>> extends Map<string, infer R> ? R : never;

const NOW = new Date();
const DAY = 86_400_000;

function row(topicId: string, p: Partial<QuizProgress>): Row {
  return {
    userId: "u1",
    topicId,
    briefRead: false,
    deepRead: false,
    completedAt: null,
    checksRight: 0,
    checksTotal: 0,
    lastReviewAt: null,
    reviewCount: 0,
    updatedAt: NOW,
    ...p,
  } as Row;
}

function setProgress(rows: Row[]) {
  vi.mocked(rs.getTopicProgress).mockResolvedValue(new Map(rows.map((r) => [r.topicId, r])));
}

const PUBLIC_KEYS = new Set(["id", "kind", "lang", "prompt", "code", "options", "lines", "topic"]);
const python = allTopics("python");

beforeEach(() => {
  vi.mocked(rs.getStudyPlan).mockResolvedValue(null);
  vi.mocked(store.attemptCountsByItem).mockResolvedValue(new Map());
  setProgress([]);
});

describe("getQuiz", () => {
  it("never sends answer, why or expect", async () => {
    for (const track of ["python", "ai-ml"] as const) {
      for (let run = 0; run < 5; run++) {
        const quiz = await getQuiz("u1", { track, scope: "all", count: 20 });
        for (const c of quiz.checks) {
          for (const key of Object.keys(c)) expect(PUBLIC_KEYS.has(key)).toBe(true);
          const json = JSON.stringify(c);
          const real = getCheck(c.id)!.check;
          expect(json).not.toContain(JSON.stringify(real.why).slice(1, -1));
          if (real.expect) expect(json).not.toContain(`"expect"`);
          expect(c.topic.id).toBe(getCheck(c.id)!.topic.id);
          expect(c.topic.title.length).toBeGreaterThan(0);
        }
      }
    }
  });

  it("respects count and mixes kinds and topics", async () => {
    for (const count of [10, 20] as const) {
      const quiz = await getQuiz("u1", { track: "python", scope: "all", count });
      expect(quiz.checks).toHaveLength(count);
      expect(quiz.note).toBeUndefined();
      const kinds = new Set(quiz.checks.map((c) => c.kind));
      expect(kinds.size).toBeGreaterThanOrEqual(4);
      expect(new Set(quiz.checks.map((c) => c.topic.id)).size).toBe(count);
      expect(new Set(quiz.checks.map((c) => c.id)).size).toBe(count);
      expect(quiz.seed.length).toBeGreaterThan(4);
    }
  });

  it("gives a different set each time", async () => {
    const a = await getQuiz("u1", { track: "ai-ml", scope: "all", count: 10 });
    const b = await getQuiz("u1", { track: "ai-ml", scope: "all", count: 10 });
    const same = a.checks.filter((c) => b.checks.some((d) => d.id === c.id)).length;
    expect(same).toBeLessThan(10);
    expect(a.seed).not.toBe(b.seed);
  });

  it("asks only about studied topics when there are enough of them", async () => {
    const studied = python.slice(0, 15);
    setProgress(studied.map((t) => row(t.id, { briefRead: true })));
    const quiz = await getQuiz("u1", { track: "python", scope: "studied", count: 10 });
    expect(quiz.checks).toHaveLength(10);
    expect(quiz.note).toBeUndefined();
    const ids = new Set(studied.map((t) => t.id));
    for (const c of quiz.checks) expect(ids.has(c.topic.id)).toBe(true);
  });

  it("fills weak spots from studied topics, then from the whole track, and says so", async () => {
    const [w1, w2, ...rest] = python;
    const weakRows = [
      row(w1.id, { completedAt: NOW, checksRight: 1, checksTotal: 5 }),
      row(w2.id, { completedAt: new Date(NOW.getTime() - 30 * DAY), checksRight: 5, checksTotal: 5 }),
    ];
    // Two weak topics (a low score, and one due for recall) plus plenty of studied ones.
    setProgress([...weakRows, ...rest.slice(0, 12).map((t) => row(t.id, { deepRead: true }))]);
    let quiz = await getQuiz("u1", { track: "python", scope: "weak", count: 10 });
    expect(quiz.checks).toHaveLength(10);
    expect(quiz.note).toBe("widenedToStudied");
    const topics = quiz.checks.map((c) => c.topic.id);
    expect(topics).toContain(w1.id);
    expect(topics).toContain(w2.id);
    const known = new Set([w1.id, w2.id, ...rest.slice(0, 12).map((t) => t.id)]);
    for (const id of topics) expect(known.has(id)).toBe(true);

    // Only the weak ones: the rest comes from the whole track.
    setProgress(weakRows);
    quiz = await getQuiz("u1", { track: "python", scope: "weak", count: 20 });
    expect(quiz.checks).toHaveLength(20);
    expect(quiz.note).toBe("widenedToAll");
  });

  it("keeps to one stage, widening only when the stage is too small", async () => {
    const st = stages("python")[0];
    const inStage = new Set(st.topics.map((t) => t.id));
    const quiz = await getQuiz("u1", { track: "python", scope: "stage", stageId: st.no, count: 10 });
    expect(quiz.checks).toHaveLength(10);
    const fromStage = quiz.checks.filter((c) => inStage.has(c.topic.id)).length;
    if (quiz.note === "widenedToAll") expect(fromStage).toBeGreaterThan(0);
    else expect(fromStage).toBe(10);
  });

  it("prefers questions the learner hasn't answered yet", async () => {
    const few = python.slice(0, 3);
    setProgress(few.map((t) => row(t.id, { briefRead: true })));
    const seen = new Map<string, number>();
    for (const t of few) t.checks.forEach((_, i) => seen.set(`${t.id}#c${i}`, i === 0 ? 0 : 3));
    vi.mocked(store.attemptCountsByItem).mockResolvedValue(seen);
    const quiz = await getQuiz("u1", { track: "python", scope: "studied", count: 3 });
    for (const c of quiz.checks) expect(c.id.endsWith("#c0")).toBe(true);
  });
});

describe("buildQuiz and spreadOut", () => {
  it("never puts two questions from one topic side by side when it can avoid it", () => {
    const topics = python.slice(0, 4);
    for (let run = 0; run < 20; run++) {
      const { picks } = buildQuiz(
        { topics, progress: new Map() },
        { scope: "all", count: 12 }
      );
      expect(picks).toHaveLength(12);
      for (let i = 1; i < picks.length; i++) expect(picks[i].topic.id).not.toBe(picks[i - 1].topic.id);
    }
  });

  it("lays out a lopsided set as well as it can", () => {
    const items = [
      ...Array.from({ length: 3 }, (_, i) => ({ topicId: "a", kind: "predict", n: i })),
      ...Array.from({ length: 2 }, (_, i) => ({ topicId: "b", kind: "concept", n: i })),
    ];
    const out = spreadOut(items);
    expect(out.map((x) => x.topicId).join("")).toBe("ababa");
  });

  it("says when the whole track is too small", () => {
    const { picks, note } = buildQuiz({ topics: python.slice(0, 1), progress: new Map() }, { scope: "all", count: 20 });
    expect(picks.length).toBe(python[0].checks.length);
    expect(note).toBe("short");
  });
});
