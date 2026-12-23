import { describe, expect, it } from "vitest";
import { getCheck } from "@/content/roadmap";
import { getItem } from "@/content/registry";
import { buildExamState } from "@/server/exams";
import { bandFor, BLUEPRINTS, certGate, certId, currentSection, isLate, scoreExam, type ExamState } from "@/server/exams/engine";

describe("exam blueprints", () => {
  it("draws each section from the right kinds, with no question twice", () => {
    const s = buildExamState("oa-campus", "python", "seed-1");
    expect(s.sections.map((x) => x.key)).toEqual(["concepts", "output", "review", "coding"]);
    const all = s.sections.flatMap((x) => x.ids);
    expect(new Set(all).size).toBe(all.length);
    const kinds = (key: string) => s.sections.find((x) => x.key === key)!.ids.map((id) => getCheck(id)!.check.kind);
    expect(kinds("concepts").every((k) => k === "concept" || k === "scenario")).toBe(true);
    expect(kinds("output").every((k) => k === "predict" || k === "fill")).toBe(true);
    const coding = s.sections.find((x) => x.key === "coding")!.ids;
    expect(coding).toHaveLength(2);
    expect(coding.every((id) => getItem(id)?.kind === "code")).toBe(true);
  });

  it("spreads a certificate exam across many topics", () => {
    const s = buildExamState("cert", "python", "seed-2");
    expect(s.sections).toHaveLength(1);
    const ids = s.sections[0].ids;
    expect(ids).toHaveLength(BLUEPRINTS.cert.sections[0].count);
    expect(new Set(ids.map((id) => getCheck(id)!.topic.id)).size).toBe(ids.length);
  });

  it("is stable for a seed", () => {
    expect(buildExamState("oa-product", "ai-ml", "x")).toEqual(buildExamState("oa-product", "ai-ml", "x"));
  });
});

describe("exam scoring", () => {
  const state: ExamState = {
    sections: [
      {
        key: "concepts",
        minutes: 1,
        ids: ["a", "b", "c"],
        startedAt: "2026-12-22T10:00:00Z",
        submittedAt: "2026-12-22T10:01:00Z",
        answers: { a: { choice: 0, correct: true }, b: { choice: 1, correct: false }, c: { choice: 0, correct: true, late: true } },
      },
      {
        key: "coding",
        minutes: 1,
        ids: ["p"],
        startedAt: "2026-12-22T10:01:00Z",
        submittedAt: "2026-12-22T10:02:00Z",
        answers: { p: { code: "x", correct: null } },
      },
    ],
  };
  const area = (id: string) => ({ key: id === "a" ? "s1" : "s2", title: id, href: "/" });

  it("scores right answers, drops late ones and leaves ungraded code out", () => {
    const r = scoreExam("oa-campus", "python", state, area, new Date("2026-12-22T10:00:00Z"), new Date("2026-12-22T10:02:00Z"));
    expect(r.right).toBe(1);
    expect(r.total).toBe(3);
    expect(r.sections[1]).toMatchObject({ ungraded: 1, total: 0 });
    expect(r.areas[0].key).toBe("s2");
    expect(r.passed).toBeNull();
  });

  it("knows the current section and late submits", () => {
    expect(currentSection(state)).toBe(-1);
    const sec = { ...state.sections[0], submittedAt: null };
    expect(isLate(sec, new Date("2026-12-22T10:01:30Z"))).toBe(false);
    expect(isLate(sec, new Date("2026-12-22T10:02:00Z"))).toBe(true);
  });

  it("gives certificate bands", () => {
    expect(bandFor(95, 70)).toBe("distinction");
    expect(bandFor(82, 70)).toBe("merit");
    expect(bandFor(70, 70)).toBe("pass");
    expect(bandFor(69.9, 70)).toBeNull();
  });
});

describe("certificate gate", () => {
  const topics = [
    { id: "a", tier: "core" as const },
    { id: "b", tier: "core" as const },
    { id: "c", tier: "interview" as const },
    { id: "d", tier: "interview" as const },
    { id: "m", tier: "mastery" as const },
  ];
  const now = new Date("2026-12-22T00:00:00Z");
  it("needs an account, half the core and interview topics, and a week between attempts", () => {
    expect(certGate({ isGuest: true, topics, completed: () => true, lastFinishedAt: null, now }).reason).toBe("guest");
    expect(certGate({ isGuest: false, topics, completed: (id) => id === "a", lastFinishedAt: null, now })).toMatchObject({ reason: "locked", done: 1, needed: 2 });
    const recent = new Date("2026-12-20T00:00:00Z");
    expect(certGate({ isGuest: false, topics, completed: () => true, lastFinishedAt: recent, now }).reason).toBe("cooldown");
    expect(certGate({ isGuest: false, topics, completed: () => true, lastFinishedAt: new Date("2026-12-10T00:00:00Z"), now }).open).toBe(true);
  });

  it("makes readable ids", () => {
    const id = certId(new Uint8Array(12).map((_, i) => i * 37));
    expect(id).toMatch(/^[A-Z2-9]{12}$/);
  });
});
