import { describe, expect, it } from "vitest";
import { curriculumFor, getItemsForSkill } from "@/content/registry";
import { pickInterviewItems, INTERVIEW_QUESTIONS } from "@/server/learner/interview";
import { answerPlacement, createPlacement, nextPlacementQuestion, placementResult, PLACEMENT_MAX_QUESTIONS } from "@/server/learner/placement";
import { buildTodayPlan, pickCheckItems } from "@/server/learner/plan";
import { getItem } from "@/content/registry";
import type { MasteryStatus } from "@/types/learning";

const skills = curriculumFor("dsa-python");

function runPlacement(knowsUpTo: number, skip = false) {
  let s = nextPlacementQuestion(createPlacement(skills), getItemsForSkill);
  while (!s.done) {
    const item = getItem(s.currentItemId!)!;
    if (item.kind !== "mcq") throw new Error("placement items are multiple choice");
    const idx = skills.findIndex((k) => k.id === item.skillId);
    const knows = idx <= knowsUpTo;
    s = answerPlacement(s, { itemId: item.id, correct: knows, skipped: skip }, getItemsForSkill);
  }
  return s;
}

describe("placement", () => {
  it("finishes within the question limit", () => {
    expect(runPlacement(8).history.length).toBeLessThanOrEqual(PLACEMENT_MAX_QUESTIONS);
  });

  it("puts the boundary near what the learner knows and never marks anything known", () => {
    const s = runPlacement(8);
    const result = placementResult(s);
    for (const v of Object.values(result)) expect(v).toBeLessThan(0.95);
    expect(result[skills[0].id]).toBeGreaterThanOrEqual(0.7);
    expect(result[skills[skills.length - 1].id]).toBeLessThanOrEqual(0.2);
    expect(Math.abs(s.lo - 9)).toBeLessThanOrEqual(2);
  });

  it("treats skipping as not knowing", () => {
    const s = runPlacement(skills.length, true);
    expect(s.lo).toBe(0);
    expect(Math.max(...Object.values(placementResult(s)))).toBeLessThanOrEqual(0.2);
  });

  it("ignores an answer for a question that wasn't asked", () => {
    const s = nextPlacementQuestion(createPlacement(skills), getItemsForSkill);
    expect(answerPlacement(s, { itemId: "nope", correct: true, skipped: false }, getItemsForSkill)).toBe(s);
  });
});

describe("today plan", () => {
  const status = (map: Record<string, MasteryStatus>) => (id: string) => map[id] ?? "not_learned";

  it("orders reviews, then prove-it, then the next new skill", () => {
    const plan = buildTodayPlan({
      curriculum: skills,
      status: status({ [skills[0].id]: "known", [skills[1].id]: "shaky" }),
      dueSkillIds: [skills[0].id],
      itemsFor: getItemsForSkill,
      attemptsByItem: new Map(),
      dailyMinutes: 30,
    });
    expect(plan.reviews.map((r) => r.skillId)).toEqual([skills[0].id]);
    expect(plan.prove[0].skillId).toBe(skills[1].id);
    expect(plan.prove[0].itemIds).toHaveLength(2);
    expect(plan.learn?.skillId).toBe(skills[2].id);
    expect(plan.finishedPath).toBe(false);
  });

  it("does less on a short day", () => {
    const shaky = Object.fromEntries(skills.slice(0, 5).map((s) => [s.id, "shaky" as const]));
    const plan = buildTodayPlan({
      curriculum: skills,
      status: status(shaky),
      dueSkillIds: skills.slice(0, 5).map((s) => s.id),
      itemsFor: getItemsForSkill,
      attemptsByItem: new Map(),
      dailyMinutes: 15,
    });
    expect(plan.reviews.length).toBeLessThanOrEqual(2);
    expect(plan.prove.length).toBe(1);
  });

  it("picks the least-tried check items first", () => {
    const checks = getItemsForSkill(skills[0].id).filter((i) => i.role === "check");
    const tries = new Map([[checks[0].id, 3]]);
    expect(pickCheckItems(getItemsForSkill(skills[0].id), tries, 1)[0]).not.toBe(checks[0].id);
  });
});

describe("interview picker", () => {
  it("picks distinct code questions", () => {
    const ids = pickInterviewItems(skills, () => "known", getItemsForSkill, () => 0.3);
    expect(ids).toHaveLength(INTERVIEW_QUESTIONS);
    expect(new Set(ids).size).toBe(ids.length);
    for (const id of ids) expect(getItem(id)?.kind).toBe("code");
  });
});
