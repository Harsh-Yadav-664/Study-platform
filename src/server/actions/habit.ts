"use server";

import { z } from "zod";
import { finishDaily, type DailyFinish } from "@/server/habit/daily";
import { ActionError, requireUser, run, type ActionResult } from "./guard";

const finishSchema = z.object({ attemptIds: z.array(z.string().uuid()).min(1).max(10) });

/** Score today's challenge from the server's attempt rows and count the streak day if it was clean. */
export async function finishDailyChallenge(input: z.infer<typeof finishSchema>): Promise<ActionResult<DailyFinish>> {
  return run(async () => {
    const user = await requireUser("daily", 10);
    const data = finishSchema.parse(input);
    const res = await finishDaily(user.id, data.attemptIds);
    if (!res) throw new ActionError("Answer every question of today's challenge first.", "invalid");
    return res;
  });
}
