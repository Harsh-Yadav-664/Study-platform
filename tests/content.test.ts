import { describe, expect, it } from "vitest";
import { ALL_PACKS, PATHS, allSkills, curriculumFor, getItemsForSkill } from "@/content/registry";

describe("content", () => {
  it("has unique skill and item ids", () => {
    const skills = allSkills().map((s) => s.id);
    expect(new Set(skills).size).toBe(skills.length);
    const items = ALL_PACKS.flatMap((p) => p.items.map((i) => i.id));
    expect(new Set(items).size).toBe(items.length);
  });

  it("only points to prerequisites that exist and come earlier in each path", () => {
    for (const path of PATHS) {
      const order = curriculumFor(path.id).map((s) => s.id);
      order.forEach((id, idx) => {
        const skill = allSkills().find((s) => s.id === id)!;
        for (const pre of skill.prerequisites) {
          expect(order.indexOf(pre), `${id} needs ${pre} earlier in ${path.id}`).toBeGreaterThan(-1);
          expect(order.indexOf(pre)).toBeLessThan(idx);
        }
      });
    }
  });

  it("gives every skill a hook, a solo check and at least one placement question", () => {
    for (const s of allSkills()) {
      const items = getItemsForSkill(s.id);
      expect(items.some((i) => i.role === "hook"), `${s.id} hook`).toBe(true);
      expect(items.filter((i) => i.role === "check").length, `${s.id} checks`).toBeGreaterThanOrEqual(2);
      expect(items.some((i) => i.placement), `${s.id} placement`).toBe(true);
    }
  });

  it("never gives a check item hints", () => {
    for (const s of allSkills()) for (const i of getItemsForSkill(s.id)) if (i.role === "check") expect(i.hints ?? []).toHaveLength(0);
  });
});
