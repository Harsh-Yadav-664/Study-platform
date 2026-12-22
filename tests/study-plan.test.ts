import { describe, expect, it } from "vitest";
import { allTopics, getCheck, getCard, checkId, cardId, roadmapTotals, roadmapTracks } from "@/content/roadmap";
import { buildStudyPlan, costOf, nextRecallGapDays, recallDue, type PlanTopic } from "@/server/learner/studyPlan";
import { toPlanTopics } from "@/server/learner/planTopics";

const topics: PlanTopic[] = toPlanTopics(new Set(), allTopics("python"));

function plan(daysLeft: number, minutesPerDay: number, goal: "basics" | "interview" | "mastery" = "interview", known = new Set<string>()) {
  return buildStudyPlan({ topics, goal, daysLeft, minutesPerDay, known, done: new Set() });
}

const scheduled = (p: ReturnType<typeof plan>) => p.days.flatMap((d) => d.blocks.map((b) => b.topicId));

describe("roadmap content", () => {
  it("covers zero to mastery with enough practice", () => {
    const t = roadmapTotals("python");
    expect(t.topics).toBeGreaterThanOrEqual(80);
    expect(t.cards).toBeGreaterThanOrEqual(t.topics * 3);
    expect(t.twists).toBeGreaterThan(t.topics * 2);
    expect(t.reviews).toBeGreaterThanOrEqual(t.topics * 0.8);
    for (const tp of allTopics("python")) {
      expect(tp.checks[0].answer).toBeLessThan(tp.checks[0].options.length);
      expect(getCheck(checkId(tp.id, 0))?.topic.id).toBe(tp.id);
      expect(getCard(cardId(tp.id, 0))?.topic.id).toBe(tp.id);
    }
    expect(getCheck("nope#c0")).toBeUndefined();
  });

  it("has an AI/ML track at the same depth, with ids that never clash with Python's", () => {
    const t = roadmapTotals("ai-ml");
    expect(t.topics).toBeGreaterThanOrEqual(60);
    expect(t.cards).toBeGreaterThanOrEqual(t.topics * 3);
    expect(t.twists).toBeGreaterThan(t.topics * 2);
    for (const tp of allTopics("ai-ml")) expect(tp.id.startsWith("ai-")).toBe(true);
    const everyTrack = roadmapTracks().reduce((n, tr) => n + roadmapTotals(tr).topics, 0);
    expect(allTopics().length).toBe(everyTrack);
  });
});

describe("study plans", () => {
  it("fits every interview topic into 3 days and goes deep on the most-asked ones", () => {
    const p = plan(3, 240);
    const inScope = allTopics("python").filter((t) => t.tier !== "mastery").map((t) => t.id);
    expect(new Set(scheduled(p))).toEqual(new Set(inScope));
    expect(p.days).toHaveLength(3);
    expect(p.totals.fits).toBe(true);
    for (const d of p.days) expect(d.blocks.reduce((n, b) => n + b.minutes, 0)).toBeLessThanOrEqual(240);
  });

  it("never drops a topic when time is very short; the low-value ones become a checklist glance", () => {
    const p = plan(1, 60);
    const inScope = allTopics("python").filter((t) => t.tier !== "mastery").length;
    expect(scheduled(p)).toHaveLength(inScope);
    expect(p.totals.depth.glance).toBeGreaterThan(0);
    const glanced = p.days.flatMap((d) => d.blocks).filter((b) => b.depth === "glance").map((b) => b.topicId);
    const firstGlanced = allTopics("python").find((t) => t.id === glanced[0])!;
    const deepOrBrief = p.days.flatMap((d) => d.blocks).filter((b) => b.depth !== "glance");
    if (deepOrBrief.length) {
      const best = allTopics("python").find((t) => t.id === deepOrBrief[0].topicId)!;
      expect(best.yield).toBeGreaterThanOrEqual(firstGlanced.yield);
    }
  });

  it("goes deep on everything with 3 months", () => {
    const p = plan(90, 90, "mastery");
    expect(p.totals.depth.deep).toBe(allTopics("python").length);
    expect(p.beyond).toHaveLength(0);
    expect(p.days[p.days.length - 1].final).toBe(true);
  });

  it("keeps higher tiers out of scope but lists them", () => {
    const p = plan(30, 60, "basics");
    expect(p.beyond.length).toBeGreaterThan(0);
    expect(scheduled(p).every((id) => allTopics("python").find((t) => t.id === id)!.tier === "core")).toBe(true);
  });

  it("only skims what you already know", () => {
    const known = new Set(allTopics("python").slice(0, 10).map((t) => t.id));
    const p = plan(3, 120, "interview", known);
    const blocks = p.days.flatMap((d) => d.blocks).filter((b) => known.has(b.topicId));
    expect(blocks.every((b) => b.depth === "skim" || b.depth === "glance")).toBe(true);
  });

  it("skips finished topics", () => {
    const done = new Set(allTopics("python").slice(0, 5).map((t) => t.id));
    const p = buildStudyPlan({ topics, goal: "interview", daysLeft: 7, minutesPerDay: 60, known: new Set(), done });
    expect(scheduled(p).some((id) => done.has(id))).toBe(false);
  });

  it("prices depths in order", () => {
    const t = topics[3];
    expect(costOf(t, "glance")).toBeLessThan(costOf(t, "skim"));
    expect(costOf(t, "skim")).toBeLessThan(costOf(t, "brief"));
    expect(costOf(t, "brief")).toBeLessThan(costOf(t, "deep"));
  });
});

describe("recall spacing", () => {
  it("uses hour-to-day gaps before a near deadline and longer gaps far out", () => {
    expect(nextRecallGapDays(0, 3)).toBe(1);
    expect(nextRecallGapDays(1, 3)).toBe(1);
    expect(nextRecallGapDays(1, 90)).toBeGreaterThanOrEqual(5);
    expect(nextRecallGapDays(3, 90)).toBeGreaterThan(nextRecallGapDays(1, 90));
  });

  it("is due the next day after finishing, and never after the deadline", () => {
    const done = new Date("2026-12-10T10:00:00Z");
    expect(recallDue({ completedAt: done, lastReviewAt: null, reviewCount: 0 }, null, new Date("2026-12-10T20:00:00Z"))).toBe(false);
    expect(recallDue({ completedAt: done, lastReviewAt: null, reviewCount: 0 }, null, new Date("2026-12-11T08:00:00Z"))).toBe(true);
    expect(
      recallDue({ completedAt: done, lastReviewAt: null, reviewCount: 0 }, new Date("2026-12-09T00:00:00Z"), new Date("2026-12-12T00:00:00Z"))
    ).toBe(false);
  });
});
