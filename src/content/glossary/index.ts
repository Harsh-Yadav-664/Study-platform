import { DATA_GENERAL } from "./general";
import { DATA_ML } from "./ml";
import { DATA_PYTHON } from "./python";
import { DATA_DSA } from "./dsa";

/**
 * The glossary: the words lessons keep using, each with a Hindi meaning, a one-line plain
 * explanation in English and in Hindi, and a tiny example. Original wording.
 *
 * Data files hold one entry per line: id | term | other forms (comma separated) | Hindi meaning |
 * English line | Hindi line | example. A line starting with # is a comment.
 */
export interface GlossaryEntry {
  id: string;
  term: string;
  aliases: string[];
  /** The Hindi word or short phrase for it */
  hindi: string;
  en: string;
  hi: string;
  example: string;
  topic: "python" | "dsa" | "ml" | "general";
}

function parse(block: string, topic: GlossaryEntry["topic"]): GlossaryEntry[] {
  return block
    .split("\n")
    .map((l) => l.trim())
    .filter((l) => l && !l.startsWith("#"))
    .map((l) => {
      const parts = l.split("|").map((p) => p.trim());
      if (parts.length !== 7) throw new Error(`Glossary line needs 7 fields: ${l}`);
      const [rawId, term, aliases, hindi, en, hi, example] = parts;
      const id = rawId.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
      return { id, term, aliases: aliases ? aliases.split(",").map((a) => a.trim()).filter(Boolean) : [], hindi, en, hi, example, topic };
    });
}

export const GLOSSARY: GlossaryEntry[] = [
  ...parse(DATA_PYTHON, "python"),
  ...parse(DATA_DSA, "dsa"),
  ...parse(DATA_ML, "ml"),
  ...parse(DATA_GENERAL, "general"),
].sort((a, b) => a.term.localeCompare(b.term, "en", { sensitivity: "base" }));

const byId = new Map(GLOSSARY.map((g) => [g.id, g]));
export function getTerm(id: string): GlossaryEntry | undefined {
  return byId.get(id);
}

/** Every written form of an entry, longest first, for matching in lesson text. */
export function formsOf(g: GlossaryEntry): string[] {
  return [g.term, ...g.aliases].sort((a, b) => b.length - a.length);
}
