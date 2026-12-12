import { describe, expect, it } from "vitest";
import { PLACEMENT_QUESTIONS, RUNG_ITEMS, SKILL_NODES } from "@/data";
import { createInitialBktState } from "@/server/learner/bkt";
import { PlacementQuestionSchema, RungItemSchema, SkillNodeSchema } from "@/lib/schemas";
import { getOrderedSkillsForPath } from "@/server/learner/skillGraph";
import { ALL_SERVER_CHALLENGES } from "@/server/challenges";
import { gradePythonOnServer } from "@/server/pythonRunner";

describe("Skill Graph & Multi-Rung Content Validation", () => {
  it("validates all 16 SkillNodes against Zod schema and prerequisite references", () => {
    const ids = new Set(SKILL_NODES.map((s) => s.id));
    const challengeIds = new Set(ALL_SERVER_CHALLENGES.map((c) => c.id));
    expect(SKILL_NODES.length).toBe(16);

    for (const skill of SKILL_NODES) {
      const parsed = SkillNodeSchema.safeParse(skill);
      expect(parsed.success, `Invalid skill ${skill.id}`).toBe(true);
      for (const prereq of skill.prerequisites) {
        expect(ids.has(prereq), `Missing prereq ${prereq} on ${skill.id}`).toBe(true);
      }
      for (const cid of skill.linkedChallengeIds) {
        expect(challengeIds.has(cid), `Unknown linkedChallengeId ${cid}`).toBe(true);
      }
    }
  });

  it("pulls unmastered Python prerequisites automatically when starting ML path", () => {
    const orderedFresh = getOrderedSkillsForPath("ml-python", SKILL_NODES, {});
    expect(orderedFresh[0]?.path).toBe("python-fundamentals");
    expect(orderedFresh.some((s) => s.id === "py-lists-mutability")).toBe(true);
    expect(orderedFresh.some((s) => s.id === "ml-numpy-broadcasting")).toBe(true);

    // When all Python prereqs are known, ML path focuses straight on ML skills
    const allKnown = Object.fromEntries(
      SKILL_NODES.filter((s) => s.path !== "ml-python").map((s) => [
        s.id,
        { ...createInitialBktState(s.id), pKnown: 0.98, status: "known" as const },
      ])
    );
    const orderedAfterMastery = getOrderedSkillsForPath("ml-python", SKILL_NODES, allKnown);
    expect(orderedAfterMastery.every((s) => s.path === "ml-python")).toBe(true);
  });

  it("validates all RungItems and PlacementQuestions with Zod", () => {
    const skillIds = new Set(SKILL_NODES.map((s) => s.id));
    for (const item of RUNG_ITEMS) {
      expect(RungItemSchema.safeParse(item).success, `Invalid rung item ${item.id}`).toBe(true);
      expect(skillIds.has(item.skillId), `Unknown skill ${item.skillId}`).toBe(true);
    }
    for (const q of PLACEMENT_QUESTIONS) {
      expect(PlacementQuestionSchema.safeParse(q).success, `Invalid placement q ${q.id}`).toBe(
        true
      );
      expect(skillIds.has(q.skillId), `Unknown skill ${q.skillId}`).toBe(true);
    }
    // Every skill should have at least one interactive rung check or exercise
    for (const s of SKILL_NODES) {
      const items = RUNG_ITEMS.filter((r) => r.skillId === s.id);
      expect(items.length, `Skill ${s.id} has no rung items`).toBeGreaterThanOrEqual(2);
    }
  });

  it("ensures all executable fix_bug and unaided_check starter stubs run cleanly and fail before solving", async () => {
    const execItems = RUNG_ITEMS.filter((r) => r.starterCode && r.tests && r.tests.length > 0);
    for (const item of execItems) {
      const res = await gradePythonOnServer({
        code: item.starterCode!,
        astRules: item.astRules,
        tests: item.tests!,
      });
      if (res.runner === "unavailable") return;
      expect(res.syntaxError, `Starter syntax error on ${item.id}`).toBeUndefined();
      expect(res.ok, `Starter unexpectedly passed on ${item.id}`).toBe(false);
    }
  }, 20_000);
});
