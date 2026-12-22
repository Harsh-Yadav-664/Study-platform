import { describe, expect, it } from "vitest";
import { allTopics, getCheck } from "@/content/roadmap";
import { interleave } from "@/lib/interleave";
import { pickDaily } from "@/server/habit/daily";
import { countDay, dayGap, EMPTY_STREAK, istDay, liveStreak, MAX_FREEZES } from "@/server/habit/streak";
import { buildQuiz, type QuizProgress } from "@/server/quiz";

describe("streak", () => {
  it("uses the calendar day in India", () => {
    expect(istDay(new Date("2026-12-22T18:40:00Z"))).toBe("2026-12-23");
    expect(istDay(new Date("2026-12-22T18:20:00Z"))).toBe("2026-12-22");
    expect(dayGap("2026-12-30", "2027-01-02")).toBe(3);
  });

  it("counts consecutive days and ignores a second count on the same day", () => {
    let s = countDay(EMPTY_STREAK, "2026-12-01").state;
    s = countDay(s, "2026-12-02").state;
    expect(s.current).toBe(2);
    expect(countDay(s, "2026-12-02").state).toBe(s);
  });

  it("earns a freeze every 7th day, up to the cap, and spends them on missed days", () => {
    let s = EMPTY_STREAK;
    for (let d = 1; d <= 21; d++) s = countDay(s, `2026-12-${String(d).padStart(2, "0")}`).state;
    expect(s.current).toBe(21);
    expect(s.freezes).toBe(MAX_FREEZES);
    const u = countDay(s, "2026-12-24"); // 22 and 23 missed
    expect(u.spent).toBe(2);
    expect(u.state.current).toBe(22);
    expect(u.state.freezes).toBe(0);
  });

  it("restarts when more days were missed than freezes cover", () => {
    let s = countDay(EMPTY_STREAK, "2026-12-01").state;
    s = countDay(s, "2026-12-02").state;
    const u = countDay(s, "2026-12-05");
    expect(u.restarted).toBe(true);
    expect(u.state.current).toBe(1);
    expect(u.state.best).toBe(2);
  });

  it("shows a streak that can still be saved, and 0 once it can't", () => {
    const s = { ...EMPTY_STREAK, current: 5, best: 5, lastDay: "2026-12-10", freezes: 1 };
    expect(liveStreak(s, "2026-12-10")).toEqual({ current: 5, alive: true, doneToday: true });
    expect(liveStreak(s, "2026-12-12").alive).toBe(true);
    expect(liveStreak(s, "2026-12-13").current).toBe(0);
  });
});

describe("daily challenge", () => {
  const topics = allTopics("python");
  const none = new Map<string, QuizProgress>();
  it("draws three distinct questions, the same ones for the same seed", () => {
    const input = { topics, progress: none, seen: new Map<string, number>(), deadline: null, now: new Date() };
    const a = pickDaily(input, "u1:2026-12-22");
    expect(a).toHaveLength(3);
    expect(new Set(a).size).toBe(3);
    expect(pickDaily(input, "u1:2026-12-22")).toEqual(a);
    expect(a.every((id) => getCheck(id))).toBe(true);
  });

  it("takes fresh questions from the next topics not finished yet", () => {
    const done = new Map<string, QuizProgress>(
      topics.slice(0, 10).map((t) => [
        t.id,
        { briefRead: true, deepRead: false, completedAt: new Date(), checksRight: 5, checksTotal: 5, lastReviewAt: new Date(), reviewCount: 1 },
      ])
    );
    const ids = pickDaily({ topics, progress: done, seen: new Map(), deadline: null, now: new Date() }, "seed");
    const fresh = ids.slice(1).map((id) => getCheck(id)!.topic.order);
    expect(fresh.every((o) => o >= 10 && o < 18)).toBe(true);
  });
});

describe("mixed practice", () => {
  it("takes one question per topic and keeps neighbours in different stages", () => {
    const topics = allTopics("python");
    const studied = new Map<string, QuizProgress>(
      topics.map((t) => [t.id, { briefRead: true, deepRead: false, completedAt: null, checksRight: 0, checksTotal: 0, lastReviewAt: null, reviewCount: 0 }])
    );
    let r = 0.42;
    const rand = () => (r = (r * 9301 + 49297) % 233280) / 233280;
    const { picks } = buildQuiz({ topics, progress: studied, rand }, { scope: "mixed", count: 20 });
    expect(picks).toHaveLength(20);
    expect(new Set(picks.map((p) => p.topic.id)).size).toBe(20);
    for (let i = 1; i < picks.length; i++) expect(picks[i].topic.stage).not.toBe(picks[i - 1].topic.stage);
  });

  it("interleaves groups round-robin, keeping order inside a group", () => {
    expect(interleave(["a1", "a2", "b1", "c1", "c2"], (x) => x[0])).toEqual(["a1", "b1", "c1", "a2", "c2"]);
  });
});
