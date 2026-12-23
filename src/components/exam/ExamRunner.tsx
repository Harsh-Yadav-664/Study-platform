"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState, useTransition } from "react";
import { ArrowDown, ArrowUp, Flag } from "lucide-react";
import { CodeEditor } from "@/components/CodeEditor";
import { CodeBlock, Markdown } from "@/components/Markdown";
import { optionOrder } from "@/components/roadmap/shuffle";
import { tf } from "@/lib/i18n";
import { useLang, useT } from "@/lib/i18n/client";
import { runInBrowser, warmBrowserPython, type BrowserRunOutcome } from "@/lib/pyodideClient";
import { submitExamSection } from "@/server/actions/exams";
import type { ExamQuestion } from "@/server/exams";

type Answer = { choice?: number | null; lineIds?: string[]; code?: string };

function qid(q: ExamQuestion): string {
  return q.type === "check" ? q.check.id : q.id;
}

function mmss(ms: number): string {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

/**
 * One timed section of a test. No hints, no coach, no answers until the end: answers are kept here
 * and sent once, on submit or when the timer runs out, and graded on the server.
 */
export function ExamRunner({
  examId,
  index,
  sectionTitle,
  questions,
  endsAt,
  serverNow,
}: {
  examId: string;
  index: number;
  sectionTitle: string;
  questions: ExamQuestion[];
  endsAt: string;
  serverNow: string;
}) {
  const t = useT();
  const lang = useLang();
  const router = useRouter();
  const [skew] = useState(() => new Date(serverNow).getTime() - Date.now());
  const end = new Date(endsAt).getTime();
  const [left, setLeft] = useState(() => end - (Date.now() + skew));
  const [at, setAt] = useState(0);
  const [answers, setAnswers] = useState<Record<string, Answer>>(() =>
    Object.fromEntries(
      questions.map((q) => [
        qid(q),
        q.type === "code" ? { code: q.starter } : q.check.kind === "order" ? { lineIds: q.check.lines.map((l) => l.id) } : {},
      ])
    )
  );
  const [touchedOrder, setTouchedOrder] = useState<Set<string>>(new Set());
  const [flags, setFlags] = useState<Set<string>>(new Set());
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  const sent = useRef(false);

  useEffect(() => {
    if (questions.some((q) => q.type === "code")) warmBrowserPython();
  }, [questions]);

  const answered = useCallback(
    (q: ExamQuestion) => {
      const a = answers[qid(q)] ?? {};
      if (q.type === "code") return Boolean(a.code && a.code.trim() !== q.starter.trim());
      if (q.check.kind === "order") return touchedOrder.has(q.check.id);
      return a.choice !== undefined && a.choice !== null;
    },
    [answers, touchedOrder]
  );

  const submit = useCallback(() => {
    if (sent.current) return;
    sent.current = true;
    start(async () => {
      const payload = questions.map((q) => {
        const a = answers[qid(q)] ?? {};
        if (q.type === "code") return { id: q.id, code: a.code ?? "" };
        if (q.check.kind === "order") return touchedOrder.has(q.check.id) ? { id: q.check.id, lineIds: a.lineIds } : { id: q.check.id };
        return { id: q.check.id, choice: a.choice ?? null };
      });
      const r = await submitExamSection({ id: examId, index, answers: payload });
      if (!r.ok) {
        setError(r.error);
        sent.current = false;
        return;
      }
      router.refresh();
    });
  }, [answers, examId, index, questions, router, touchedOrder]);

  useEffect(() => {
    const id = setInterval(() => {
      const l = end - (Date.now() + skew);
      setLeft(l);
      if (l <= 0) submit();
    }, 500);
    return () => clearInterval(id);
  }, [end, skew, submit]);

  const q = questions[at];
  const done = questions.filter(answered).length;
  const low = left < 60_000;

  return (
    <div>
      <div className="sticky top-16 z-10 bg-paper border-b border-rule py-3 flex flex-wrap items-center gap-x-6 gap-y-2">
        <p className="font-semibold">{sectionTitle}</p>
        <p className={`font-mono text-[18px] ${low ? "text-red" : ""}`} role="timer" aria-live={low ? "assertive" : "off"}>
          {mmss(left)}
        </p>
        <p className="text-[14.5px] text-ink-3">{tf(lang, "exam.answered", { n: done, total: questions.length })}</p>
        <button type="button" className="btn btn-sm ml-auto" onClick={() => setConfirming(true)} disabled={pending}>
          {t("exam.submitSection")}
        </button>
      </div>

      <nav className="mt-4 flex flex-wrap gap-1.5" aria-label={t("exam.questions")}>
        {questions.map((x, i) => {
          const id = qid(x);
          const cur = i === at;
          return (
            <button
              key={id}
              type="button"
              onClick={() => setAt(i)}
              aria-current={cur ? "step" : undefined}
              className={`w-9 h-9 border-[1.5px] font-mono text-[13px] relative ${cur ? "border-red text-red" : answered(x) ? "border-ink bg-paper-2" : "border-rule text-ink-3"}`}
            >
              {i + 1}
              {flags.has(id) && <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-mustard rounded-full" aria-label={t("exam.flagged")} />}
            </button>
          );
        })}
      </nav>

      {confirming && (
        <div className="mt-4 sheet p-5 border-l-[3px] border-l-mustard" role="alertdialog" aria-labelledby="exam-confirm">
          <p id="exam-confirm" className="font-semibold">
            {questions.length - done > 0 ? tf(lang, "exam.confirmUnanswered", { n: questions.length - done }) : t("exam.confirmAll")}
          </p>
          <p className="mt-1 text-[15px] text-ink-2">{t("exam.confirmNote")}</p>
          <div className="mt-4 flex gap-3">
            <button type="button" className="btn btn-sm" onClick={submit} disabled={pending}>
              {pending ? t("exam.submitting") : t("exam.submitNow")}
            </button>
            <button type="button" className="btn btn-sm btn-paper" onClick={() => setConfirming(false)} disabled={pending}>
              {t("exam.keepGoing")}
            </button>
          </div>
        </div>
      )}
      {error && (
        <p className="mt-3 text-red" role="alert">
          {error}
        </p>
      )}

      {q && (
        <section className="mt-5 sheet p-5 md:p-7" aria-label={tf(lang, "exam.questionN", { n: at + 1 })}>
          <div className="flex items-center justify-between gap-3">
            <p className="kicker">{tf(lang, "exam.questionN", { n: at + 1 })}</p>
            <button
              type="button"
              className="link-quiet text-[14px] inline-flex items-center gap-1.5"
              aria-pressed={flags.has(qid(q))}
              onClick={() =>
                setFlags((f) => {
                  const n = new Set(f);
                  if (n.has(qid(q))) n.delete(qid(q));
                  else n.add(qid(q));
                  return n;
                })
              }
            >
              <Flag size={14} aria-hidden /> {flags.has(qid(q)) ? t("exam.unflag") : t("exam.flag")}
            </button>
          </div>
          {q.type === "check" ? (
            <CheckQuestion
              key={q.check.id}
              examId={examId}
              q={q}
              answer={answers[q.check.id] ?? {}}
              onAnswer={(a) => setAnswers((all) => ({ ...all, [q.check.id]: a }))}
              onOrderTouched={() => setTouchedOrder((s) => new Set(s).add(q.check.id))}
            />
          ) : (
            <CodeQuestion key={q.id} q={q} code={answers[q.id]?.code ?? q.starter} onCode={(code) => setAnswers((all) => ({ ...all, [q.id]: { code } }))} />
          )}
          <div className="mt-6 flex justify-between gap-3">
            <button type="button" className="btn btn-sm btn-paper" disabled={at === 0} onClick={() => setAt(at - 1)}>
              ← {t("exam.prev")}
            </button>
            <button type="button" className="btn btn-sm btn-paper" disabled={at === questions.length - 1} onClick={() => setAt(at + 1)}>
              {t("exam.next")} →
            </button>
          </div>
        </section>
      )}
    </div>
  );
}

function CheckQuestion({
  examId,
  q,
  answer,
  onAnswer,
  onOrderTouched,
}: {
  examId: string;
  q: Extract<ExamQuestion, { type: "check" }>;
  answer: Answer;
  onAnswer: (a: Answer) => void;
  onOrderTouched: () => void;
}) {
  const t = useT();
  const c = q.check;
  const perm = useMemo(() => (c.kind !== "order" ? optionOrder(c.options.length, `${examId}:${c.id}`) : []), [c, examId]);
  return (
    <div className="mt-3">
      <Markdown text={c.prompt} />
      {c.kind !== "order" && c.code && <CodeBlock code={c.code} className="mt-3 text-[14.5px]" />}
      {c.kind === "order" ? (
        <ol className="mt-4 space-y-2">
          {(answer.lineIds ?? c.lines.map((l) => l.id)).map((id, i, arr) => {
            const line = c.lines.find((l) => l.id === id)!;
            const move = (to: number) => {
              if (to < 0 || to >= arr.length) return;
              const next = [...arr];
              const [x] = next.splice(i, 1);
              next.splice(to, 0, x);
              onAnswer({ lineIds: next });
              onOrderTouched();
            };
            return (
              <li key={id} className="flex items-center gap-2">
                <pre className="codeblock flex-1 !my-0 text-[14px] whitespace-pre">{line.text}</pre>
                <button type="button" className="btn btn-sm btn-paper" aria-label={t("exam.moveUp")} onClick={() => move(i - 1)}>
                  <ArrowUp size={14} aria-hidden />
                </button>
                <button type="button" className="btn btn-sm btn-paper" aria-label={t("exam.moveDown")} onClick={() => move(i + 1)}>
                  <ArrowDown size={14} aria-hidden />
                </button>
              </li>
            );
          })}
        </ol>
      ) : (
        <div className="mt-4 grid gap-2" role="radiogroup">
          {perm.map((orig) => {
            const on = answer.choice === orig;
            return (
              <button
                key={orig}
                type="button"
                role="radio"
                aria-checked={on}
                onClick={() => onAnswer({ choice: orig })}
                className={`text-left px-4 py-3 border-[1.5px] ${on ? "border-red bg-paper-2" : "border-rule hover:border-ink"}`}
              >
                <Markdown text={c.options[orig]} />
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

function CodeQuestion({ q, code, onCode }: { q: Extract<ExamQuestion, { type: "code" }>; code: string; onCode: (c: string) => void }) {
  const t = useT();
  const lang = useLang();
  const [run, setRun] = useState<BrowserRunOutcome | null>(null);
  const [running, setRunning] = useState(false);
  return (
    <div className="mt-3">
      {q.title && <p className="text-[14px] text-ink-3">{q.title}</p>}
      <Markdown text={q.prompt} />
      <div className="mt-4">
        <CodeEditor value={code} onChange={onCode} height={300} />
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button
          type="button"
          className="btn btn-sm btn-paper"
          disabled={running}
          onClick={async () => {
            setRunning(true);
            setRun(await runInBrowser(code, q.visibleTests, q.needsNumpy));
            setRunning(false);
          }}
        >
          {running ? t("exam.running") : t("exam.runSamples")}
        </button>
        <span className="text-[14px] text-ink-3">{tf(lang, "exam.hiddenTests", { n: q.hiddenTestCount })}</span>
      </div>
      {run && (
        <div className="mt-3 text-[14.5px]" aria-live="polite">
          {run.kind === "timeout" && <p className="text-red">{t("exam.timeout")}</p>}
          {run.kind === "error" && <p className="text-red">{run.message}</p>}
          {run.kind === "result" && (
            <ul className="space-y-1">
              {run.result.error && run.result.phase === "load" && (
                <li className="text-red font-mono">
                  {run.result.error.type}: {run.result.error.message}
                </li>
              )}
              {run.result.tests.map((x) => (
                <li key={x.name} className={x.passed ? "text-moss" : "text-red"}>
                  {x.passed ? "✓" : "✗"} {x.name}
                  {!x.passed && x.message ? <span className="text-ink-2"> · {x.message}</span> : null}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
