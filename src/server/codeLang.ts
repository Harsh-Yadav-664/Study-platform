import { cookies } from "next/headers";
import type { CodeLang, RoadmapCheck } from "@/content/roadmap/schema";
import type { TrackId } from "@/content/tracks";

/** Cookie the code tabs set when the learner picks Python, C++ or Java (src/components/CodeTabs.tsx). */
export const CODE_LANG_COOKIE = "lf_code_lang";

/** The learner's code language for DSA, or null when they haven't picked one. */
export async function codeLangPref(): Promise<CodeLang | null> {
  try {
    const v = (await cookies()).get(CODE_LANG_COOKIE)?.value;
    return v === "python" || v === "cpp" || v === "java" ? v : null;
  } catch {
    return null; // outside a request (tests, scripts)
  }
}

/**
 * DSA checks come in Python, C++ and Java. With a language picked, checks that show code in
 * another language are left out of quizzes, the daily challenge and topic checks; questions
 * without code always stay. Other tracks have one language, so nothing is filtered there.
 */
export function keepForLang(track: TrackId, c: RoadmapCheck, pref: CodeLang | null): boolean {
  if (!pref || track !== "dsa") return true;
  if (c.kind !== "predict" && c.kind !== "fill" && c.kind !== "order") return true;
  return (c.lang ?? "python") === pref;
}
