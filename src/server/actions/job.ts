"use server";

import { z } from "zod";
import { contentLang } from "@/content/i18n/lang";
import { t, tf } from "@/lib/i18n";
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
        tooLong
          ? tf(contentLang(), "job.tooLong", { n: JD_MAX_CHARS.toLocaleString("en-IN") })
          : t(contentLang(), "job.tooShort"),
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
      return { id: m.id, label: areaLabel(m.id, m.label), hits: m.hits, topics, skills, covered, total: topics.length + skills.length };
    });
    const loc = (u: { id: string; label: string; hits: string[] }) => ({ ...u, label: areaLabel(u.id, u.label) });
    return { areas, pending: a.pending.map(loc), untaught: a.untaught.map(loc) };
  });
}

/** Area names in Hindi, by area id (the English is in src/lib/jd.ts). */
const JD_LABEL_HI: Record<string, string> = {
  cpp: "C++",
  "low-latency": "Low-latency और high-performance systems",
  java: "Java",
  spring: "Spring Boot और Java backends",
  "competitive-programming": "Competitive programming",
  quant: "Quant puzzles, probability और trading coding",
  "python-core": "Core Python",
  oop: "Object-oriented design",
  "python-advanced": "Advanced Python",
  concurrency: "Async और concurrency",
  testing: "Testing",
  "code-quality": "Typing और code quality",
  "web-apis": "Web APIs और backends",
  packaging: "Environments और packaging",
  scripting: "Scripting और automation",
  performance: "Performance और debugging",
  dsa: "Data structures और algorithms",
  "coding-interviews": "Coding interviews",
  databases: "Python से databases",
  shipping: "Shipping: Docker, CI और deploys",
  security: "Secure coding",
  scraping: "Web scraping",
  maths: "ML के लिए maths और statistics",
  "data-wrangling": "NumPy और pandas",
  eda: "Data को explore और visualise करना",
  ml: "Machine learning models",
  features: "Data prep और feature engineering",
  evaluation: "Model evaluation",
  "deep-learning": "Deep learning",
  nlp: "NLP और transformers",
  "llm-apps": "LLM apps, RAG और agents",
  mlops: "MLOps और deployment",
  sql: "Advanced SQL और data modelling",
  nosql: "NoSQL stores",
  containers: "Kubernetes और orchestration",
  cloud: "Cloud platforms",
  "big-data": "Big data और pipelines",
  git: "Git और version control",
  linux: "Linux और shell",
  frontend: "Front-end web",
  "other-languages": "दूसरी languages",
  "system-design": "System design",
  bi: "BI और spreadsheets",
};

function areaLabel(id: string, en: string): string {
  return contentLang() === "hi" ? (JD_LABEL_HI[id] ?? en) : en;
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
