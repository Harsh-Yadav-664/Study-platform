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
    await store.setFocusPref(user.id, track);
    // A track with practice paths also moves the enrolled path, so the skill map follows.
    // A roadmap-only track (C++, Java, competitive coding) keeps the current path.
    const e = await store.getEnrollment(user.id);
    // Roadmap-only tracks have no path of their own; a new learner gets DSA practice, which they all use.
    const pathId = getTrack(track).paths[0] ?? (e ? null : "dsa-python");
    if (!pathId) return { saved: true as const };
    if (e && trackForPath(e.pathId) === track) return { saved: true as const };
    await store.saveEnrollment(user.id, {
      pathId,
      dailyMinutes: e?.dailyMinutes ?? 45,
      targetDate: e?.targetDate ?? null,
    });
    return { saved: true as const };
  });
}
