import type { TrackId } from "@/content/tracks";

/**
 * Data shapes for the profile page. Pure types only, so UI components can import them.
 * Each panel id maps to one data type (PanelDataMap); the registry and the component map
 * are both keyed by it, so TypeScript keeps a loader and its component in step.
 */

/** The signed-in user as the page has it (Better Auth session user). */
export interface ProfileUser {
  id: string;
  name: string;
  email?: string | null;
  isAnonymous?: boolean | null;
  createdAt?: Date | string | null;
}

/** Something the learner was scored on: a roadmap topic (quick checks) or a skill (exercises). */
export interface AreaScore {
  kind: "topic" | "skill";
  id: string;
  title: string;
  /** Where it lives, e.g. "Python · Stage 2" */
  where: string;
  right: number;
  total: number;
  /** 0..1 */
  score: number;
  /** ISO time of the last answer, if known */
  lastAt: string | null;
  /** Where to practise it */
  href: string;
}

export interface StageScore {
  track: TrackId;
  no: number;
  title: string;
  done: number;
  total: number;
  /** Quick-check answers right / given, over finished topics in this stage */
  right: number;
  answered: number;
  /** First topic of this stage not finished yet */
  nextTopic: { id: string; title: string } | null;
}

export interface RevisionItem {
  topicId: string;
  title: string;
  reason: "due" | "low" | "old";
  detail: string;
  href: string;
}

export interface NextStep {
  title: string;
  why: string;
  href: string;
}

/* ---------------- panel data ---------------- */

export interface SummaryData {
  name: string;
  isGuest: boolean;
  memberSince: string | null;
  focusTrack: { id: TrackId; title: string };
  streak: { current: number; best: number; activeDays: number };
  tracks: {
    id: TrackId;
    title: string;
    focused: boolean;
    roadmap: { done: number; total: number } | null;
    skills: { proven: number; total: number };
  }[];
  answered: number;
  firstTry: { right: number; total: number };
  solo: { alone: number; attempted: number };
}

export interface ActivityDay {
  date: string;
  count: number;
}

export interface ActivityEntry {
  date: string;
  title: string;
  href: string | null;
  detail: string;
}

export interface ActivityData {
  days: ActivityDay[];
  totals: { topics: number; checks: number; reviews: number; practice: number };
  recent: ActivityEntry[];
}

export interface StrengthsData {
  strong: AreaScore[];
  weak: AreaScore[];
  stages: StageScore[];
  stageTrackTitle: string;
}

export interface MistakesData {
  entries: { tag: string; label: string; count: number; lastSeen: string; href: string; skill: { id: string; title: string } | null }[];
  total: number;
}

export interface ReviseData {
  dueSkills: { count: number; titles: string[] };
  dueCards: number;
  topics: RevisionItem[];
  /** Roadmap topics finished so far (tells "nothing yet" from "all fresh") */
  finishedTopics: number;
}

/** The activity strip plus whether the learner has ever done anything (tells "new" from "quiet lately"). */
export type ActivityPanelData = ActivityData & { everActive: boolean };

export interface NextStepsData {
  steps: NextStep[];
}

export interface AccountData {
  isGuest: boolean;
  email: string | null;
  plans: { key: string; title: string; daysLeft: number; href: string }[];
}

export interface HabitData {
  streak: { current: number; best: number; freezes: number; alive: boolean; doneToday: boolean };
  certificates: { id: string; track: string; band: string; issued: string }[];
  lastTest: { id: string; kind: string; track: string; pct: number; date: string } | null;
}

export interface ReadinessData {
  roles: { id: string; title: string; score: number }[];
  best: { title: string; score: number; boost: { title: string; href: string } | null } | null;
}

export interface PanelDataMap {
  summary: SummaryData;
  "next-steps": NextStepsData;
  habit: HabitData;
  readiness: ReadinessData;
  activity: ActivityPanelData;
  revise: ReviseData;
  strengths: StrengthsData;
  mistakes: MistakesData;
  account: AccountData;
}

export type PanelId = keyof PanelDataMap;

/** A panel as the page gets it: loaded, or failed (the page shows a small note for that one). */
export type LoadedPanel =
  | {
      [K in PanelId]: {
        id: K;
        title: string;
        description: string;
        wide: boolean;
        status: "ok";
        data: PanelDataMap[K];
      };
    }[PanelId]
  | { id: PanelId; title: string; description: string; wide: boolean; status: "error" };
