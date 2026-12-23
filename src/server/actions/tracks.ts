"use server";

import { z } from "zod";
import { getTrack, TRACK_IDS, trackForPath } from "@/content/tracks";
import * as store from "@/server/learner/store";
import { liveTracks } from "@/server/tracks";
import { ActionError, requireUser, run, type ActionResult } from "./guard";

const focusSchema = z.object({ track: z.enum(TRACK_IDS) });

/**
 * Focus on a subject. The learner's path becomes the track's main path (unless they're already
 * on one of its paths), so Today, the skill map and the default roadmap follow it.
 * Mastery, reviews and plans for other tracks are kept.
 */
export async function setFocusTrack(input: z.infer<typeof focusSchema>): Promise<ActionResult<{ saved: true }>> {
  return run(async () => {
    const user = await requireUser("focus", 20);
    const { track } = focusSchema.parse(input);
    if (!liveTracks().some((t) => t.id === track)) throw new ActionError("That subject isn't ready yet.", "invalid");
    const pathId = getTrack(track).paths[0];
    // Focus follows the enrolled skill path; a roadmap-only track has none to enrol in.
    if (!pathId) throw new ActionError("Pick a subject that has practice paths, or open its roadmap.", "invalid");
    const e = await store.getEnrollment(user.id);
    if (e && trackForPath(e.pathId) === track) return { saved: true as const };
    await store.saveEnrollment(user.id, {
      pathId,
      dailyMinutes: e?.dailyMinutes ?? 45,
      targetDate: e?.targetDate ?? null,
    });
    return { saved: true as const };
  });
}
