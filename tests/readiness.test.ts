import { describe, expect, it } from "vitest";
import type { TrackId } from "@/content/tracks";
import { stages } from "@/content/roadmap";
import { skillsInPath } from "@/content/registry";
import { getRole, ROLES } from "@/content/roles";
import { roleUnits, scoreUnits, topicScore } from "@/server/readiness";

const stageTopics = (track: TrackId, stage: string) => {
  const st = stages(track).find((s) => s.id === stage);
  return st ? { title: st.title, topics: st.topics } : undefined;
};

describe("job readiness", () => {
  it("every role points at stages that exist", () => {
    for (const r of ROLES) for (const s of r.stages) expect(stageTopics(s.track, s.stage), `${r.id} ${s.stage}`).toBeDefined();
  });

  it("scores topics by finishing and check score", () => {
    expect(topicScore(undefined)).toBe(0);
    expect(topicScore({ completed: false, read: true, right: 0, total: 0 })).toBe(0.25);
    expect(topicScore({ completed: true, read: true, right: 1, total: 5 })).toBe(0.5);
    expect(topicScore({ completed: true, read: true, right: 5, total: 5 })).toBe(1);
  });

  it("goes from 0 to 100 and names the biggest gains first", () => {
    const role = getRole("sde-intern")!;
    const none = roleUnits(role, () => undefined, () => 0, stageTopics, skillsInPath, "Exercises");
    const r0 = scoreUnits(role, none);
    expect(r0.score).toBe(0);
    expect(r0.boosts).toHaveLength(3);
    expect(r0.boosts[0].points).toBeGreaterThanOrEqual(r0.boosts[2].points);
    const all = roleUnits(role, () => ({ completed: true, read: true, right: 5, total: 5 }), () => 1, stageTopics, skillsInPath, "Exercises");
    const r1 = scoreUnits(role, all);
    expect(r1.score).toBe(100);
    expect(r1.boosts).toHaveLength(0);
  });

  it("leaves mastery-tier topics out", () => {
    const role = getRole("python-developer")!;
    const units = roleUnits(role, () => undefined, () => 0, stageTopics, skillsInPath, "Exercises");
    const ids = new Set(units.map((u) => u.id));
    const mastery = stages("python").flatMap((s) => s.topics).filter((t) => t.tier === "mastery");
    expect(mastery.some((t) => ids.has(t.id))).toBe(false);
  });
});
