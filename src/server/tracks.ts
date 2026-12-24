import { allTopics, hasRoadmap, roadmapTracks } from "@/content/roadmap";
import { skillsInPath } from "@/content/registry";
import { allTracks, getTrack, isTrackId, trackForPath, type TrackId } from "@/content/tracks";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";

/**
 * The subject the learner is focused on: the one they picked (any track, roadmap-only ones too),
 * else the track of the path they're enrolled in.
 */
export async function focusTrack(userId: string): Promise<TrackId> {
  const [pref, e] = await Promise.all([store.getFocusPref(userId), store.getEnrollment(userId)]);
  if (pref && isTrackId(pref) && (hasRoadmap(pref) || getTrack(pref).paths.length > 0)) return pref;
  return trackForPath(e?.pathId);
}

/** Tracks that exist on the site right now: a roadmap is built or at least one skill is written. */
export function liveTracks() {
  return allTracks().filter((t) => hasRoadmap(t.id) || t.paths.some((p) => skillsInPath(p).length > 0));
}

export interface TrackCard {
  /** Topics planned in the outline while the track is still being written, else null */
  planned: number | null;
  id: TrackId;
  title: string;
  blurb: string;
  focused: boolean;
  /** False for a roadmap-only track: there is no skill path to focus on */
  canFocus: boolean;
  roadmap: { done: number; total: number } | null;
  skills: { proven: number; total: number };
  plan: { days: number; minutesPerDay: number; daysLeft: number } | null;
}

export async function getTracksView(userId: string): Promise<{ focus: TrackId; tracks: TrackCard[] }> {
  const [focus, progress, mastery, plans] = await Promise.all([
    focusTrack(userId),
    rs.getTopicProgress(userId),
    store.getMasteryMap(userId),
    rs.getStudyPlans(userId),
  ]);
  return {
    focus,
    tracks: liveTracks().map((t) => {
      const topics = allTopics(t.id);
      const skills = t.paths.flatMap((p) => skillsInPath(p));
      const plan = plans.find((p) => p.planKey === t.id);
      return {
        id: t.id,
        title: t.title,
        blurb: t.blurb,
        focused: t.id === focus,
        canFocus: true,
        planned: t.planned && topics.length < t.planned ? t.planned : null,
        roadmap: hasRoadmap(t.id) ? { done: topics.filter((x) => progress.get(x.id)?.completedAt).length, total: topics.length } : null,
        skills: { proven: skills.filter((s) => mastery[s.id]?.status === "known").length, total: skills.length },
        plan: plan ? { days: plan.days, minutesPerDay: plan.minutesPerDay, daysLeft: rs.planDaysLeft(plan) } : null,
      };
    }),
  };
}

/** Which roadmap to show: the one asked for if it exists, else the focus track's, else the first built one. */
export async function roadmapTrack(userId: string, requested: string | undefined): Promise<TrackId> {
  if (isTrackId(requested) && hasRoadmap(requested)) return requested;
  const focus = await focusTrack(userId);
  return hasRoadmap(focus) ? focus : roadmapTracks()[0];
}

/** Tracks with a roadmap, for the switcher on /roadmap and /plan. */
export function roadmapTrackTabs(): { id: TrackId; title: string }[] {
  return roadmapTracks().map((id) => ({ id, title: getTrack(id).title }));
}
