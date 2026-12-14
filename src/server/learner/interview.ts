import type { Item, Skill } from "@/content/schema";
import type { MasteryStatus } from "@/types/learning";

export const INTERVIEW_MINUTES = 30;
export const INTERVIEW_QUESTIONS = 3;

/** Picks interview questions from skills you've covered (or the first few if none yet). */
export function pickInterviewItems(
  curriculum: Skill[],
  status: (skillId: string) => MasteryStatus,
  itemsFor: (skillId: string) => Item[],
  rand: () => number = Math.random
): string[] {
  let pool = curriculum.filter((s) => status(s.id) !== "not_learned");
  if (pool.length < INTERVIEW_QUESTIONS) pool = curriculum.slice(0, Math.max(INTERVIEW_QUESTIONS, pool.length + 2));
  // later skills are closer to interview level: weight toward them
  const skills = [...pool].sort((a, b) => curriculum.indexOf(b) - curriculum.indexOf(a) + (rand() - 0.5) * 6);
  const out: string[] = [];
  for (const s of skills) {
    const candidates = itemsFor(s.id).filter(
      (i) => i.kind === "code" && (i.role === "write" || i.role === "check" || i.role === "fix") && i.level >= 2
    );
    const fallback = itemsFor(s.id).filter((i) => i.kind === "code" && (i.role === "write" || i.role === "check"));
    const list = candidates.length ? candidates : fallback;
    if (list.length === 0) continue;
    out.push(list[Math.floor(rand() * list.length)].id);
    if (out.length === INTERVIEW_QUESTIONS) break;
  }
  return out;
}
