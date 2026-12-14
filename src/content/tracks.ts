import type { PathId } from "./schema";

/**
 * A track is one subject on the site (Python, AI/ML, DSA...). Every track plugs into the
 * same engine: an optional roadmap (built from content-src/roadmaps/<track>/ into
 * src/content/roadmap/<track>.json) and the skill paths whose ladders give hands-on practice.
 *
 * To add a subject: add it here, add its folder to TRACKS in content-src/roadmaps/build.py,
 * import its JSON in src/content/roadmap/index.ts, and add its skill packs to the registry.
 * A track shows on the site only once it has a roadmap loaded or at least one skill.
 */

export const TRACK_IDS = ["python", "ai-ml", "dsa"] as const;
export type TrackId = (typeof TRACK_IDS)[number];

export interface TrackDef {
  id: TrackId;
  title: string;
  /** One line, plain words */
  blurb: string;
  /** True when content-src/roadmaps/<id>/ builds a roadmap for this track */
  roadmap: boolean;
  /** Skill paths that belong to this track, the main one first (it becomes the learner's path on focus) */
  paths: PathId[];
}

export const TRACKS: TrackDef[] = [
  {
    id: "python",
    title: "Python",
    blurb: "From your first line to interview depth and internals.",
    roadmap: true,
    paths: ["python-foundations", "python-intermediate"],
  },
  {
    id: "ai-ml",
    title: "AI and ML",
    blurb: "Maths, NumPy, pandas, classic models, deep learning, LLM apps and shipping them.",
    roadmap: true,
    paths: ["ml-python"],
  },
  {
    id: "dsa",
    title: "DSA in Python",
    blurb: "The patterns behind most coding rounds, practised hands-on.",
    roadmap: false,
    paths: ["dsa-python"],
  },
];

export function isTrackId(x: string | null | undefined): x is TrackId {
  return (TRACK_IDS as readonly string[]).includes(x ?? "");
}

export function getTrack(id: TrackId): TrackDef {
  return TRACKS.find((t) => t.id === id)!;
}

/** The track a skill path belongs to. */
export function trackForPath(pathId: string | null | undefined): TrackId {
  return TRACKS.find((t) => (t.paths as string[]).includes(pathId ?? ""))?.id ?? "python";
}
