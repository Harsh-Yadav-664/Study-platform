import { formsOf, GLOSSARY, type GlossaryEntry } from "./index";

/** What a lesson page gets for each glossary word it uses (small: only the words present). */
export interface GlossaryHit {
  id: string;
  term: string;
  /** Written forms to underline in the text */
  forms: string[];
  hindi: string;
  /** The one-line meaning in the reader's language */
  line: string;
  example: string;
}

/**
 * Everyday English words that are also glossary terms: shown on the glossary page, never
 * underlined in lessons, where they'd mostly mean the everyday thing ("set up", "value for money").
 */
const NO_LINK = new Set([
  "value", "type", "set", "key", "object", "file", "return", "index", "import", "process", "lock", "label",
  "feature", "model", "property", "scope", "slice", "identity", "mock", "input", "output", "code", "program",
  "condition", "version", "memory", "client", "server", "cache", "security", "cloud", "interview", "statement",
  "expression", "operator", "constant", "library", "mean", "attention", "temperature", "recall", "precision",
  "shape", "agent", "token", "batch", "loss", "weight", "training", "baseline", "threshold", "pipeline", "cycle",
]);

/** Python words that mean something else in ML text ("class" there is a category of the label). */
const ML_CLASH = new Set(["class", "instance", "inheritance", "abstraction"]);

/** Plain-English words that only mean the technical thing in an ML lesson. */
const ML_ONLY = new Set(["ml"]);

const ACRONYM = /^[A-Z0-9-]{2,6}$/;

function escape(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

/** A regex that finds a form as a whole word (not inside a longer word or identifier). */
export function formPattern(form: string): RegExp {
  const flags = ACRONYM.test(form) ? "g" : "gi";
  return new RegExp(`(?<![A-Za-z0-9_])${escape(form)}(?![A-Za-z0-9_])`, flags);
}

function present(g: GlossaryEntry, plain: string): boolean {
  return formsOf(g).some((f) => formPattern(f).test(plain));
}

/** Text with code (fences and `inline`) removed: words inside code are never underlined. */
export function stripCode(md: string): string {
  return md.replace(/```[\s\S]*?```/g, " ").replace(/`[^`\n]*`/g, " ");
}

/**
 * The glossary words used in some lesson text, for one subject. ML words are left out of
 * Python lessons (there "precision" means float precision, not the metric).
 */
export function glossaryHits(texts: readonly string[], opts: { lang: "en" | "hi"; track: string; max?: number }): GlossaryHit[] {
  const plain = stripCode(texts.join("\n"));
  const ml = opts.track === "ai-ml";
  const out: GlossaryHit[] = [];
  for (const g of GLOSSARY) {
    if (NO_LINK.has(g.id)) continue;
    if (g.topic === "ml" && !ml) continue;
    if (!ml && ML_ONLY.has(g.id)) continue;
    if (ml && ML_CLASH.has(g.id)) continue;
    if (!present(g, plain)) continue;
    out.push({ id: g.id, term: g.term, forms: formsOf(g), hindi: g.hindi, line: opts.lang === "hi" ? g.hi : g.en, example: g.example });
    if (out.length >= (opts.max ?? 60)) break;
  }
  return out;
}
