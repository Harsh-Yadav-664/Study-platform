import type { Depth } from "@/server/learner/studyPlan";

export const DEPTH_LABEL: Record<Depth, string> = { glance: "Glance", skim: "Skim", brief: "Brief", deep: "In depth" };

export const DEPTH_NOTE: Record<Depth, string> = {
  glance: "read the checklist and the brief's first lines",
  skim: "you know it: skim, then take the check",
  brief: "brief view, then the quick check",
  deep: "in-depth view, the check, and hands-on practice",
};

export const TIER_LABEL = { core: "Core", interview: "Interview level", mastery: "Mastery" } as const;
