"use server";

import { z } from "zod";
import { allTopicsRaw, getTopic } from "@/content/roadmap";
import { getSkill } from "@/content/registry";
import { getTrack } from "@/content/tracks";
import { analyzeJd, JD_AREAS, JD_MAX_CHARS, planTopicIds, type JdTopic } from "@/lib/jd";
import * as rs from "@/server/learner/roadmapStore";
import { GOALS, type Goal } from "@/server/learner/studyPlan";
import * as store from "@/server/learner/store";
import type { MasteryStatus } from "@/types/learning";
import { ActionError, requireUser, run, type ActionResult } from "./guard";

/*
 * Paste a job description, see what it asks for against what you know, build a plan for it.
 * The text is read once here with a fixed keyword dictionary (src/lib/jd.ts). It is never
 * stored, logged or sent to an AI model; only the chosen area ids come back to save a plan.
 */

function jdTopics(): JdTopic[] {
  // English titles: the job-ad areas match English words in titles.
  return allTopicsRaw().map((t) => ({ id: t.id, track: t.track, title: t.title, tier: t.tier }));
}

const analyzeSchema = z.object({ text: z.string().trim().min(40, "Paste a bit more of the job description.").max(JD_MAX_CHARS) });

export interface JobTopic {
  id: string;
  title: string;
  trackTitle: string;
  tier: "core" | "interview" | "mastery";
  /** done: quick check finished. known: its practice skill is proven. new: still to learn. */
  state: "done" | "known" | "new";
}

export interface JobArea {
  id: string;
  label: string;
  hits: string[];
  topics: JobTopic[];
  skills: { id: string; title: string; status: MasteryStatus }[];
  covered: number;
  total: number;
}

export interface JobAnalysis {
  areas: JobArea[];
  pending: { id: string; label: string; hits: string[] }[];
  untaught: { id: string; label: string; hits: string[] }[];
}

export async function analyzeJob(input: z.infer<typeof analyzeSchema>): Promise<ActionResult<JobAnalysis>> {
  return run(async () => {
    const user = await requireUser("jd", 10);
    const parsed = analyzeSchema.safeParse(input);
    if (!parsed.success) {
      const tooLong = parsed.error.issues.some((i) => i.code === "too_big");
      throw new ActionError(
        tooLong ? `That's longer than ${JD_MAX_CHARS.toLocaleString("en-IN")} characters. Paste just the requirements part.` : "Paste a bit more of the job description.",
        "invalid"
      );
    }
    const a = analyzeJd(parsed.data.text, jdTopics());
    const [progress, mastery] = await Promise.all([rs.getTopicProgress(user.id), store.getMasteryMap(user.id)]);
    const status = (id: string): MasteryStatus => mastery[id]?.status ?? "not_learned";
    const areas = a.areas.map((m): JobArea => {
      const topics = m.topicIds.map((id): JobTopic => {
        const t = getTopic(id)!;
        const state = progress.get(id)?.completedAt ? "done" : t.skill && status(t.skill) === "known" ? "known" : "new";
        return { id, title: t.title, trackTitle: getTrack(t.track).title, tier: t.tier, state };
      });
      const skills = m.skills.flatMap((id) => {
        const s = getSkill(id);
        return s ? [{ id, title: s.title, status: status(id) }] : [];
      });
      const covered = topics.filter((t) => t.state !== "new").length + skills.filter((s) => s.status === "known").length;
      return { id: m.id, label: m.label, hits: m.hits, topics, skills, covered, total: topics.length + skills.length };
    });
    return { areas, pending: a.pending, untaught: a.untaught };
  });
}

const AREA_IDS = JD_AREAS.map((a) => a.id) as [string, ...string[]];

const buildSchema = z.object({
  areaIds: z.array(z.enum(AREA_IDS)).min(1).max(AREA_IDS.length),
  goal: z.enum(["basics", "interview", "mastery"]),
  days: z.number().int().min(1).max(365),
  minutesPerDay: z.number().int().min(15).max(600),
  label: z.string().trim().min(1).max(60).optional(),
});

/** Save the "jd" plan: the chosen areas' topics within the goal's tiers, sized to the time given. */
export async function buildJobPlan(input: z.infer<typeof buildSchema>): Promise<ActionResult<{ topics: number }>> {
  return run(async () => {
    const user = await requireUser("plan", 20);
    const data = buildSchema.parse(input);
    const tiers = new Set(GOALS[data.goal as Goal]);
    const topicIds = planTopicIds(data.areaIds, jdTopics()).filter((id) => tiers.has(getTopic(id)!.tier));
    if (topicIds.length === 0) throw new ActionError("None of those areas has topics at this goal yet. Try a deeper goal or more areas.", "invalid");
    await rs.saveStudyPlan(user.id, "jd", {
      goal: data.goal,
      source: "mine",
      days: data.days,
      minutesPerDay: data.minutesPerDay,
      label: data.label ?? "Your job description",
      topicIds,
    });
    return { topics: topicIds.length };
  });
}
