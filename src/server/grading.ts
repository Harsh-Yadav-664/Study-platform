import { z } from "zod";
import type { Item } from "@/content/schema";
import { hindiRubric } from "@/content/i18n";
import { getItemRaw } from "@/content/registry";
import { contentLang } from "@/content/i18n/lang";
import { t } from "@/lib/i18n";
import { diagnose, type Diagnosis } from "@/lib/diagnosis";
import type { HarnessResult } from "@/lib/python/harness";
import { orderLineId } from "@/server/content/public";
import { runCode } from "@/server/judge";

export const answerSchema = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("mcq"), choice: z.number().int().min(0).max(10) }),
  z.object({ kind: z.literal("order"), ids: z.array(z.string().max(40)).min(1).max(12) }),
  z.object({ kind: z.literal("code"), code: z.string().max(20_000) }),
  z.object({ kind: z.literal("explain"), text: z.string().max(2_000) }),
]);
export type Answer = z.infer<typeof answerSchema>;

export interface PublicTestResult {
  name: string;
  hidden: boolean;
  passed: boolean;
  /** Visible tests only */
  message?: string;
  error?: string;
}

export interface GradeResult {
  correct: boolean;
  /** Plain-words explanation, shown after any answer */
  explanation: string;
  /** Feedback on the specific choice or answer */
  feedback?: string;
  /** mcq: index of the right option, revealed after answering */
  correctChoice?: number;
  /** order: the right order as line ids */
  correctOrder?: string[];
  /** explain: a model answer, revealed after answering */
  sample?: string;
  /** code results */
  tests?: PublicTestResult[];
  error?: { type: string; message: string; line: number | null } | null;
  stdout?: string;
  /** When code could not be graded at all */
  judge?: "unavailable" | "timeout" | "crash";
  judgeMessage?: string;
  /** Mistake tags inferred from this answer */
  mistakeTags: string[];
  /** code: patterns spotted in the code, as questions (never the fix) */
  diagnosis?: Diagnosis[];
}

export function normalizeForRubric(text: string): string {
  return ` ${text.toLowerCase().replace(/[^a-z0-9_+\-*/=<>\[\]().'\u0900-\u097f ]+/g, " ").replace(/\s+/g, " ")} `;
}

export function gradeExplain(rubric: string[][], need: number, text: string): { hits: number; correct: boolean } {
  const norm = normalizeForRubric(text);
  const hits = rubric.filter((group) => group.some((phrase) => norm.includes(phrase.toLowerCase()))).length;
  return { hits, correct: text.trim().length >= 15 && hits >= need };
}

function codeMistakeTags(item: Item, res: HarnessResult, diagnosis: Diagnosis[]): string[] {
  const tags: string[] = [];
  if (res.error) {
    const t = res.error.type;
    if (t === "SyntaxError" || t === "IndentationError" || t === "TabError") tags.push("syntax");
    else if (t === "NameError") tags.push("undefined-name");
    else if (t === "TypeError") tags.push("type-mixup");
    else if (t === "IndexError") tags.push("off-by-one");
    else if (t === "KeyError") tags.push("missing-key");
    else if (t === "RecursionError") tags.push("no-base-case");
  }
  if (!res.ok && item.mistakeTag) tags.push(item.mistakeTag);
  for (const d of diagnosis) tags.push(d.tag);
  return [...new Set(tags)];
}

export async function gradeItem(item: Item, answer: Answer, ctx: { requestHost?: string | null } = {}): Promise<GradeResult> {
  if (answer.kind !== item.kind) throw new Error("Answer kind does not match item");
  const tagIfWrong = (ok: boolean) => (!ok && item.mistakeTag ? [item.mistakeTag] : []);

  switch (item.kind) {
    case "mcq": {
      const choice = (answer as { choice: number }).choice;
      const correct = choice === item.answer;
      return {
        correct,
        explanation: item.explanation,
        feedback: item.optionFeedback?.[choice],
        correctChoice: item.answer,
        mistakeTags: tagIfWrong(correct),
      };
    }
    case "order": {
      const ids = (answer as { ids: string[] }).ids;
      const expected = item.lines.map((_, i) => orderLineId(item.id, i));
      // Lines with identical text are interchangeable.
      const textById = new Map(expected.map((id, i) => [id, item.lines[i]]));
      const correct =
        ids.length === expected.length && ids.every((id, i) => textById.get(id) === item.lines[i]);
      return { correct, explanation: item.explanation, correctOrder: expected, mistakeTags: tagIfWrong(correct) };
    }
    case "explain": {
      const text = (answer as { text: string }).text;
      // Hindi words count too, whatever the interface language: a learner may explain in Hindi.
      const extra = hindiRubric(item);
      const rubric = item.rubric.map((g, i) => [...g, ...(extra[i] ?? [])]);
      const { correct, hits } = gradeExplain(rubric, item.need, text);
      const lang = contentLang();
      return {
        correct,
        explanation: item.explanation,
        feedback: correct
          ? t(lang, "grade.explainGood")
          : hits > 0
            ? t(lang, "grade.explainPartial")
            : t(lang, "grade.explainMiss"),
        sample: item.sample,
        mistakeTags: tagIfWrong(correct),
      };
    }
    case "code": {
      const code = (answer as { code: string }).code;
      // Run the English tests (their names feed the edge-case diagnosis), show the learner's-language names.
      const raw = getItemRaw(item.id);
      const runTests = raw && raw.kind === "code" ? raw.tests : item.tests;
      const shownName = (name: string) => item.tests[runTests.findIndex((x) => x.name === name)]?.name ?? name;
      const outcome = await runCode(
        { code, tests: runTests },
        { needsNumpy: item.needsNumpy, requestHost: ctx.requestHost }
      );
      if ("unavailable" in outcome) {
        return { correct: false, explanation: "", judge: "unavailable", judgeMessage: t(contentLang(), "grade.judgeOff"), mistakeTags: [] };
      }
      if ("timeout" in outcome) {
        return {
          correct: false,
          explanation: "",
          judge: "timeout",
          judgeMessage: t(contentLang(), "grade.timeout"),
          mistakeTags: ["infinite-loop"],
        };
      }
      if ("crash" in outcome) {
        return { correct: false, explanation: "", judge: "crash", judgeMessage: outcome.crash, mistakeTags: [] };
      }
      const correct = outcome.ok;
      const diagnosis = correct ? [] : diagnose(outcome, { entry: item.entry, lang: contentLang() });
      return {
        correct,
        explanation: correct ? item.explanation : "",
        error: outcome.error,
        stdout: outcome.stdout,
        tests: outcome.tests.map((t) =>
          t.hidden
            ? { name: shownName(t.name), hidden: true, passed: t.passed, error: t.passed ? undefined : t.error }
            : { name: shownName(t.name), hidden: false, passed: t.passed, error: t.error, message: t.message }
        ),
        mistakeTags: codeMistakeTags(item, outcome, diagnosis),
        diagnosis,
      };
    }
  }
}
