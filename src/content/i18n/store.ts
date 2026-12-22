import aiMl from "./hi/roadmap-ai-ml.json";
import cp from "./hi/roadmap-cp.json";
import cpp from "./hi/roadmap-cpp.json";
import dsa from "./hi/roadmap-dsa.json";
import java from "./hi/roadmap-java.json";
import meta from "./hi/meta.json";
import python from "./hi/roadmap-python.json";
import skills from "./hi/skills.json";

/** One stored translation: the hash of the English it was made from, and the Hindi. */
export interface Entry {
  h: string;
  hi: string;
}
export type Store = Record<string, Entry>;

/** Where scripts/i18n/hi.ts reads and writes the store files. */
export const STORE_DIR = "src/content/i18n/hi";

/** Every Hindi teaching string, keyed as in ./fields.ts. Server-only (several MB). */
export const HI: ReadonlyMap<string, Entry> = new Map(
  [python, aiMl, dsa, cpp, java, cp, skills, meta].flatMap((s) => Object.entries(s as Store))
);
