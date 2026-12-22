import { describe, expect, it } from "vitest";
import {
  addDays,
  buildActivity,
  firstTryStats,
  pickRevision,
  rankAreas,
  sayIn,
  stageScores,
  stageToFinish,
  streakFrom,
  suggestNextSteps,
  type NextStepInput,
  type RevisionCandidate,
} from "@/server/profile/insights";
import { PANELS } from "@/server/profile/panels";
import type { AreaScore, PanelDataMap, PanelId } from "@/server/profile/types";

const NOW = new Date("2026-12-18T10:00:00.000Z");
const day = (n: number) => addDays("2026-12-18", n);
const at = (n: number) => new Date(`${day(n)}T09:00:00.000Z`);

describe("streaks", () => {
  it("counts back from today, and keeps the best run across a gap", () => {
    const days = [day(-10), day(-9), day(-8), day(-7), day(-2), day(-1), day(0)];
    expect(streakFrom(days, NOW)).toEqual({ current: 3, best: 4, activeDays: 7 });
  });

  it("still shows yesterday's streak before anything is done today", () => {
    expect(streakFrom([day(-2), day(-1)], NOW).current).toBe(2);
  });

  it("drops to 0 after a missed day", () => {
    expect(streakFrom([day(-3), day(-2)], NOW)).toEqual({ current: 0, best: 2, activeDays: 2 });
  });

  it("is all zeros for a new learner", () => {
    expect(streakFrom([], NOW)).toEqual({ current: 0, best: 0, activeDays: 0 });
  });
});

describe("first tries", () => {
  it("scores only the first answer on each question, and a peeked solution is not right", () => {
    const log = [
      { itemId: "a", passed: false, solutionSeen: false, createdAt: at(-2) },
      { itemId: "a", passed: true, solutionSeen: false, createdAt: at(-1) },
      { itemId: "b", passed: true, solutionSeen: false, createdAt: at(-1) },
      { itemId: "c", passed: true, solutionSeen: true, createdAt: at(0) },
    ];
    // given out of order on purpose
    expect(firstTryStats([...log].reverse())).toEqual({ right: 1, total: 3 });
  });
});

const area = (id: string, right: number, total: number, lastDay = 0): AreaScore => ({
  kind: "topic",
  id,
  title: id,
  where: "Python · Stage 1",
  right,
  total,
  score: right / total,
  lastAt: at(lastDay).toISOString(),
  href: `/roadmap/${id}`,
});

describe("rankAreas", () => {
  it("puts the lowest scores first in weak, and needs two answers to count as strong", () => {
    const { strong, weak } = rankAreas([area("ok", 4, 5), area("bad", 1, 5), area("meh", 3, 5), area("one", 1, 1), area("top", 5, 5)]);
    expect(weak.map((a) => a.id)).toEqual(["bad", "meh"]);
    expect(strong.map((a) => a.id)).toEqual(["top", "ok"]);
  });

  it("breaks a tie on score by more wrong answers", () => {
    const { weak } = rankAreas([area("small", 1, 2), area("big", 2, 4)]);
    expect(weak.map((a) => a.id)).toEqual(["big", "small"]);
  });
});

const cand = (topicId: string, over: Partial<RevisionCandidate> = {}): RevisionCandidate => ({
  topicId,
  title: topicId,
  lastTouched: at(-2),
  right: 5,
  total: 5,
  recallDue: false,
  ...over,
});

describe("pickRevision", () => {
  it("orders due recalls, then low scores, then old topics, each topic once", () => {
    const items = pickRevision(
      [
        cand("old", { lastTouched: at(-40) }),
        cand("low", { right: 1, total: 5 }),
        cand("due-and-low", { recallDue: true, right: 0, total: 5, lastTouched: at(-5) }),
        cand("due", { recallDue: true, lastTouched: at(-1) }),
        cand("fine"),
      ],
      NOW
    );
    expect(items.map((i) => [i.topicId, i.reason])).toEqual([
      ["due-and-low", "due"],
      ["due", "due"],
      ["low", "low"],
      ["old", "old"],
    ]);
    expect(items[1].detail).toBe("Last seen yesterday");
    expect(items[2].detail).toBe("4 wrong of 5 last time");
    expect(items[0].href).toBe("/roadmap/due-and-low");
  });

  it("speaks the learner's language", () => {
    const [item] = pickRevision([cand("x", { recallDue: true, lastTouched: at(-3) })], NOW, { say: sayIn("hi") });
    expect(item.detail).toBe("आखिरी बार 3 दिन पहले देखा");
  });
});

const baseInput: NextStepInput = {
  isNew: true,
  placed: false,
  dueReviews: 0,
  dueCards: 0,
  weakest: null,
  revise: null,
  topMistake: null,
  stage: null,
  quizHref: "/quiz",
  roadmapHref: "/roadmap",
};

describe("suggestNextSteps", () => {
  it("gives a brand-new learner three ways to start", () => {
    const steps = suggestNextSteps(baseInput);
    expect(steps.map((s) => s.href)).toEqual(["/check", "/roadmap", "/plan"]);
    expect(steps.every((s) => s.title && s.why)).toBe(true);
  });

  it("skips the skill check once it's taken", () => {
    expect(suggestNextSteps({ ...baseInput, placed: true }).map((s) => s.href)).toEqual(["/roadmap", "/plan", "/quiz"]);
  });

  it("puts due reviews and the weakest area first, and never links the same page twice", () => {
    const weakest = area("loops", 1, 5);
    const steps = suggestNextSteps({
      ...baseInput,
      isNew: false,
      placed: true,
      dueReviews: 2,
      weakest,
      revise: { topicId: "loops", title: "loops", reason: "low", detail: "", href: "/roadmap/loops" },
      topMistake: { label: "Off by one", count: 3, href: "/mistakes/off-by-one" },
    });
    expect(steps.map((s) => s.href)).toEqual(["/review", "/roadmap/loops", "/mistakes/off-by-one"]);
    expect(steps[0].title).toBe("Do your 2 due reviews");
  });

  it("always has something to do, even with nothing due", () => {
    expect(suggestNextSteps({ ...baseInput, isNew: false, placed: true }).map((s) => s.href)).toEqual(["/quiz"]);
  });
});

describe("stages and activity", () => {
  it("finishes the started stage with the fewest topics left", () => {
    const t = (id: string, stage: number, done: boolean) => ({
      id,
      title: id,
      track: "python" as const,
      stage,
      stageTitle: `S${stage}`,
      done,
      right: done ? 4 : 0,
      total: done ? 5 : 0,
    });
    const stages = stageScores([t("a", 1, true), t("b", 1, false), t("c", 1, false), t("d", 2, true), t("e", 2, false)]);
    expect(stages.map((s) => [s.no, s.done, s.total, s.right, s.answered])).toEqual([
      [1, 1, 3, 4, 5],
      [2, 1, 2, 4, 5],
    ]);
    expect(stageToFinish(stages)?.nextTopic?.id).toBe("e");
  });

  it("builds a 14-day strip and groups a topic's checks into one line", () => {
    const a = buildActivity(
      [
        { at: at(0), kind: "read", key: "topic:x", title: "X", href: "/roadmap/x", passed: null },
        { at: at(0), kind: "check", key: "topic:x", title: "X", href: "/roadmap/x", passed: true },
        { at: at(0), kind: "check", key: "topic:x", title: "X", href: "/roadmap/x", passed: false },
        { at: at(-20), kind: "practice", key: "skill:y", title: "Y", href: null, passed: true },
      ],
      NOW
    );
    expect(a.days).toHaveLength(14);
    expect(a.days[13]).toEqual({ date: day(0), count: 3 });
    expect(a.totals).toEqual({ topics: 1, checks: 2, reviews: 0, practice: 0 });
    expect(a.recent).toEqual([{ date: day(0), title: "X", href: "/roadmap/x", detail: "read · 1 of 2 checks right" }]);
  });
});

describe("panel registry", () => {
  it("has exactly one definition for every panel id", () => {
    const expected: Record<PanelId, true> = {
      summary: true,
      "next-steps": true,
      habit: true,
      readiness: true,
      activity: true,
      revise: true,
      strengths: true,
      mistakes: true,
      account: true,
    } satisfies Record<keyof PanelDataMap, true>;
    const ids = PANELS.map((p) => p.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect([...ids].sort()).toEqual(Object.keys(expected).sort());
    for (const p of PANELS) {
      expect(p.title.startsWith("profile.")).toBe(true);
      expect(typeof p.load).toBe("function");
    }
  });
});
