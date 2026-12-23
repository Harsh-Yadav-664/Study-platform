import type { Depth } from "@/server/learner/studyPlan";

type L = "en" | "hi";

export const DEPTH_LABEL: Record<Depth, string> = { glance: "Glance", skim: "Skim", brief: "Brief", deep: "In depth" };
const DEPTH_LABEL_HI: Record<Depth, string> = { glance: "एक नज़र", skim: "सरसरी नज़र", brief: "Brief", deep: "विस्तार से" };

export const DEPTH_NOTE: Record<Depth, string> = {
  glance: "read the checklist and the brief's first lines",
  skim: "you know it: skim, then take the check",
  brief: "brief view, then the quick check",
  deep: "in-depth view, the check, and hands-on practice",
};
const DEPTH_NOTE_HI: Record<Depth, string> = {
  glance: "checklist और brief की पहली lines पढ़ें",
  skim: "यह आपको आता है: सरसरी नज़र डालें, फिर check दें",
  brief: "brief view, फिर quick check",
  deep: "विस्तार वाला view, check, और हाथ से practice",
};

export const TIER_LABEL = { core: "Core", interview: "Interview level", mastery: "Mastery" } as const;
const TIER_LABEL_HI = { core: "Core", interview: "Interview level", mastery: "Mastery" } as const;

export function depthLabel(lang: L, d: Depth): string {
  return (lang === "hi" ? DEPTH_LABEL_HI : DEPTH_LABEL)[d];
}
export function depthNote(lang: L, d: Depth): string {
  return (lang === "hi" ? DEPTH_NOTE_HI : DEPTH_NOTE)[d];
}
export function tierLabel(lang: L, tier: keyof typeof TIER_LABEL): string {
  return (lang === "hi" ? TIER_LABEL_HI : TIER_LABEL)[tier];
}
