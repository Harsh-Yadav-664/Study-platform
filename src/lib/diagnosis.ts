/**
 * Mistake diagnosis without AI.
 *
 * The Python harness reads the learner's syntax tree (it never runs anything extra) and reports
 * patterns such as "max starts at 0" or "prints instead of returning". This file adds a few
 * checks that need test names or the expected function name, and turns every tag into plain
 * words: a label, a Socratic question (never the fix itself) and the skill that teaches it.
 *
 * Pure and dependency-free, so the browser "Run" panel, the grader and the coach share it.
 */
import type { HarnessDiagnosis, HarnessResult } from "./python/harness";
import { MISTAKES_HI } from "./diagnosis-hi";

/** "en" or "hi": which words a mistake is named in. */
export type MistakeLang = "en" | "hi";

export interface MistakeInfo {
  /** Short name, used in the mistake notebook and Today */
  label: string;
  /** One or two plain sentences on why this goes wrong */
  why: string;
  /** A question that points at the slip without giving the fix. `{name}` is replaced by the detail. */
  ask: string;
  /** The skill that practises this, if one does */
  skill: string | null;
}

export const MISTAKES: Record<string, MistakeInfo> = {
  syntax: {
    label: "Code Python can't read (colons, brackets, quotes)",
    why: "Python stops before running anything when a colon, bracket, quote or indent is off.",
    ask: "Look at the line the error names and the line just above it. Is every bracket and quote closed, and does each if/for/def end with a colon?",
    skill: "py-basics",
  },
  "undefined-name": {
    label: "Using a name before it exists",
    why: "A name only exists after it is assigned, defined or imported, and spelling counts.",
    ask: "Where does the name in the error get its value? Is it spelled the same there, and does that line run first?",
    skill: "py-basics",
  },
  "type-mixup": {
    label: "Mixing types, like text + number",
    why: "Python won't guess how to combine different types, so it asks you to convert one of them.",
    ask: "What type is each value on that line? Try printing type() of each one.",
    skill: "py-basics",
  },
  "off-by-one": {
    label: "Off by one: positions and ranges",
    why: "Positions start at 0 and range() stops before its end, so loops easily run one step too far or too short.",
    ask: "What is the last index your loop reaches? What is the last valid index of the list?",
    skill: "py-loops",
  },
  "missing-key": {
    label: "Looking up a key that isn't there",
    why: "d[key] raises KeyError when the key is missing; .get() or a check first avoids it.",
    ask: "Can the key be missing the first time you see it? What should happen then?",
    skill: "py-dicts",
  },
  "no-base-case": {
    label: "Recursion without a stopping case",
    why: "A recursive function needs a case that returns without calling itself, and every call must move toward it.",
    ask: "Which input stops the recursion? Does every call get closer to it?",
    skill: "dsa-recursion",
  },
  "infinite-loop": {
    label: "Loops that never end",
    why: "A while loop ends only when its condition turns false, so something inside must change it.",
    ask: "Which value does the loop condition check, and where does that value change inside the loop?",
    skill: "py-loops",
  },
  "init-zero-extreme": {
    label: "Starting a max or min at 0",
    why: "If every number is negative (for a max) or above 0 (for a min), a start of 0 wins and the answer is wrong.",
    ask: "You start {name} at 0. What does your function return if every number is negative?",
    skill: "py-loops",
  },
  "print-not-return": {
    label: "Printing instead of returning",
    why: "print shows a value on screen; return hands it back to the caller. Tests check what comes back.",
    ask: "What does {name}() hand back to whoever called it? Try x = {name}(...) and then print(x).",
    skill: "py-functions",
  },
  "missing-return": {
    label: "Forgetting to return the answer",
    why: "A function with no return statement gives back None, whatever it worked out inside.",
    ask: "Which line of {name}() hands the result back? What does Python return if there isn't one?",
    skill: "py-functions",
  },
  "mutable-default": {
    label: "A list or dict as a default argument",
    why: "Default values are made once, when def runs, so every call shares the same list or dict.",
    ask: "In {name}(), what happens to the default list on the second call? Is it a fresh one?",
    skill: "pyi-mutability",
  },
  "mutate-while-iterating": {
    label: "Changing a list while looping over it",
    why: "Removing or adding items while a for loop walks the list shifts positions, so items get skipped.",
    ask: "You change {name} while a for loop walks over it. Which item gets skipped when one is removed?",
    skill: "py-lists",
  },
  "is-vs-equals": {
    label: "Using is where == is meant",
    why: "is checks for the very same object; == checks for equal values. Numbers and text need ==.",
    ask: "Do you want to know if two values are equal, or if they are the very same object in memory?",
    skill: "pyi-mutability",
  },
  "early-return": {
    label: "Returning inside the loop too early",
    why: "A return ends the whole function, so a return on the first pass means the loop never sees the rest.",
    ask: "On the very first item, does your loop already return? Which items does it never look at?",
    skill: "py-loops",
  },
  "shadowed-builtin": {
    label: "Naming a variable after a built-in",
    why: "Calling a variable list, sum or max hides Python's own function of that name for the rest of the code.",
    ask: "You named something {name}. What happens later if you need Python's own {name}()?",
    skill: "py-scope",
  },
  "hardcoded-answer": {
    label: "Returning a fixed value",
    why: "Code that returns one fixed answer passes a single example and fails every other input.",
    ask: "{name}() always returns the same value. What should change when the input changes?",
    skill: "py-functions",
  },
  "wrong-name": {
    label: "Function name doesn't match",
    why: "Tests call the function by the exact name in the task. A different spelling means they can't find it.",
    ask: "The task asks for {name}(). Is your function called exactly that?",
    skill: "py-functions",
  },
  "edge-empty": {
    label: "Forgetting the empty case",
    why: "Empty lists, strings and dicts are the first thing interviewers and tests try.",
    ask: "What should your function return for an empty input? Walk through your code with [] or \"\".",
    skill: null,
  },
  "edge-negative": {
    label: "Forgetting negative numbers",
    why: "Code tested only on positive numbers often breaks on negatives, especially comparisons and starts at 0.",
    ask: "Try your code by hand with only negative numbers. Does it still give the right answer?",
    skill: null,
  },
  "edge-zero": {
    label: "Forgetting zero",
    why: "Zero is falsy and can't be divided by, so it slips through checks like `if x:`.",
    ask: "What happens in your code when the value is 0? Does `if x:` treat it the way you want?",
    skill: null,
  },
  "edge-duplicates": {
    label: "Forgetting repeated values",
    why: "Repeated values break code that assumes every item is different, like sets or index lookups.",
    ask: "What if the same value appears twice? Which line assumes every value is unique?",
    skill: null,
  },
  "edge-single": {
    label: "Forgetting the one-item case",
    why: "Loops that compare neighbours or split in half often break when there is only one item.",
    ask: "Walk through your code with a single item. Does every line still make sense?",
    skill: null,
  },
};

export function mistakeInfo(tag: string, lang: MistakeLang = "en"): MistakeInfo | null {
  const info = MISTAKES[tag];
  if (!info) return null;
  const hi = lang === "hi" ? MISTAKES_HI[tag] : undefined;
  return hi ? { ...info, ...hi } : info;
}

export function mistakeLabelFor(tag: string, lang: MistakeLang = "en"): string {
  return mistakeInfo(tag, lang)?.label ?? tag.replace(/-/g, " ").replace(/^\w/, (c) => c.toUpperCase());
}

export interface Diagnosis {
  tag: string;
  line: number | null;
  label: string;
  /** The name involved (function, variable or test), if any */
  detail: string;
  /** The Socratic question, with the name filled in */
  ask: string;
}

/** Rebuild the question from a known tag and a detail (used server-side, so client text never reaches the coach). */
export function askFor(tag: string, detail: string, lang: MistakeLang = "en"): string | null {
  const info = mistakeInfo(tag, lang);
  return info ? info.ask.replaceAll("{name}", detail || (lang === "hi" ? "इसे" : "it")) : null;
}

// English test names, plus the Hindi words a translated test name uses.
const EDGE_WORDS: [RegExp, string][] = [
  [/\b(empty|nothing|no items|blank)\b|खाली/i, "edge-empty"],
  [/\bnegative|ऋणात्मक/i, "edge-negative"],
  [/\bzero\b|\b0\b|शून्य/i, "edge-zero"],
  [/\b(duplicate|repeat|twice|same value)|दो बार|दोहरा/i, "edge-duplicates"],
  [/\b(single|one item|one element|one number|length 1)\b|सिर्फ़ एक|सिर्फ एक|एक ही item|एक item/i, "edge-single"],
];

/** A near miss: same letters ignoring case and underscores, or at most two edits apart. */
export function nearName(a: string, b: string): boolean {
  const norm = (s: string) => s.toLowerCase().replace(/_/g, "");
  const x = norm(a);
  const y = norm(b);
  if (x === y) return true;
  if (Math.abs(x.length - y.length) > 2) return false;
  const prev = Array.from({ length: y.length + 1 }, (_, i) => i);
  for (let i = 1; i <= x.length; i++) {
    let diag = prev[0];
    prev[0] = i;
    for (let j = 1; j <= y.length; j++) {
      const tmp = prev[j];
      prev[j] = Math.min(prev[j] + 1, prev[j - 1] + 1, diag + (x[i - 1] === y[j - 1] ? 0 : 1));
      diag = tmp;
    }
  }
  return prev[y.length] <= 2;
}

/**
 * Everything we can say about a failed run, best first. Only known tags come out, so a learner
 * can't inject labels by printing fake harness output.
 */
export function diagnose(
  res: Pick<HarnessResult, "ok" | "tests" | "error" | "diagnosis" | "defined">,
  opts: { entry?: string; lang?: MistakeLang } = {}
): Diagnosis[] {
  if (res.ok) return [];
  const found: HarnessDiagnosis[] = [];
  const entries = (opts.entry ?? "").split(/[,\s]+/).filter(Boolean);
  for (const name of entries) {
    const defined = res.defined ?? [];
    if (defined.length > 0 && !defined.includes(name)) {
      const close = defined.find((d) => nearName(d, name));
      if (close || res.tests.some((t) => t.error === "NameError")) found.push({ tag: "wrong-name", line: null, detail: name });
    }
  }
  for (const d of res.diagnosis ?? []) found.push(d);
  for (const t of res.tests) {
    if (t.passed) continue;
    for (const [re, tag] of EDGE_WORDS) if (re.test(t.name)) found.push({ tag, line: null, detail: t.name });
  }
  const seen = new Set<string>();
  const out: Diagnosis[] = [];
  for (const d of found) {
    const info = mistakeInfo(d.tag, opts.lang);
    if (!info || seen.has(d.tag)) continue;
    seen.add(d.tag);
    const name = typeof d.detail === "string" ? d.detail.slice(0, 60) : "";
    out.push({
      tag: d.tag,
      line: typeof d.line === "number" ? d.line : null,
      label: info.label,
      detail: name,
      ask: info.ask.replaceAll("{name}", name || (opts.lang === "hi" ? "इसे" : "it")),
    });
  }
  return out.slice(0, 4);
}
