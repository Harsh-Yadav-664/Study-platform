import { z } from "zod";
import aiMl from "./ai-ml.json";
import cp from "./cp.json";
import cpp from "./cpp.json";
import dsa from "./dsa.json";
import java from "./java.json";
import python from "./python.json";

/**
 * Real-life use for each roadmap topic: where people use it, and a small task to try it for real.
 * Source: content-src/uses/<track>.py, built by `npm run uses:build`. English only for now.
 */
export const topicUseSchema = z.object({
  where: z.array(z.string().min(10)).min(2).max(3),
  tryIt: z.string().min(15),
});
export type TopicUse = z.infer<typeof topicUseSchema>;

const all = z.record(z.string(), topicUseSchema);
const USES = new Map<string, TopicUse>();
for (const raw of [python, aiMl, dsa, cpp, java, cp]) {
  for (const [id, use] of Object.entries(all.parse(raw))) USES.set(id, use);
}

export function topicUse(topicId: string): TopicUse | null {
  return USES.get(topicId) ?? null;
}
