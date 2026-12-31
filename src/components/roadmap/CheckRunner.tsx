"use client";

import { useEffect, useMemo, useRef, useState, useTransition } from "react";
import { ArrowDown, ArrowUp } from "lucide-react";
import { answerTopicCheck, finishTopicCheck, type CheckFeedback, type TopicCheckResult } from "@/server/actions/roadmap";
import type { PublicCheck } from "@/server/roadmap";
import { CodeBlock, InlineMd, Markdown } from "../Markdown";
import { optionOrder } from "./shuffle";
import { useLang, useT } from "@/lib/i18n/client";
import { tf, type DictKey } from "@/lib/i18n";

const KIND: Record<PublicCheck["kind"], DictKey> = {
  predict: "checkKind.predict",
  concept: "checkKind.concept",
  review: "checkKind.review",
  scenario: "checkKind.scenario",
  fill: "checkKind.fill",
  order: "checkKind.order",
};

const BLANK = "____";

/**
 * One question at a time, graded on the server, with the reason shown right after.
 * Options are shuffled on every visit; the server only ever sees original indices.
 * "Not sure, show me" is always there: it counts as a miss and teaches anyway.
 */
export function CheckRunner({
  checks,
  topicId,
  checkSet,
  seed = "",
  onFinished,
  doneLabel,
}: {
  checks: PublicCheck[];
  /** When set, the run is scored as this topic's quick check */
  topicId?: string;
  /** The signed question set for a topic check */
  checkSet?: { ids: string[]; sig: string };
  /** Seeds the option shuffle */
  seed?: string;
  onFinished?: (r: TopicCheckResult | { right: number; total: number; missed: string[]; attemptIds: string[] }) => void;
  doneLabel?: string;
}) {
  const tr = useT();
  const lang = useLang();
  const attemptIds = useRef<string[]>([]);
  const missed = useRef<string[]>([]);
  const shownAt = useRef(0);
  const [i, setI] = useState(0);
  useEffect(() => {
    shownAt.current = Date.now();
  }, [i]);
  const [picked, setPicked] = useState<number | null | undefined>(undefined);
  const [fb, setFb] = useState<CheckFeedback | null>(null);
  const [right, setRight] = useState(0);
  const [result, setResult] = useState<TopicCheckResult | { right: number; total: number; missed: string[] } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  /** "How sure are you?" for this question (topic checks only); sure-but-wrong brings the topic back sooner */
  const [sure, setSure] = useState<1 | 2 | 3 | null>(null);
  const [sureWrong, setSureWrong] = useState(0);
  const check = checks[i];
  const [lines, setLines] = useState<{ id: string; text: string }[]>(check?.kind === "order" ? check.lines : []);

  const perm = useMemo(
    () => (check && check.kind !== "order" ? optionOrder(check.options.length, `${seed}:${check.id}`) : []),
    [check, seed]
  );

  function send(choice: number | null, lineIds?: string[]) {
    if (fb || pending) return;
    setPicked(choice);
    setError(null);
    start(async () => {
      const r = await answerTopicCheck({
        checkId: check.id,
        choice,
        lineIds,
        timeMs: Date.now() - shownAt.current,
        confidence: topicId && choice !== null ? sure : null,
      });
      if (!r.ok) {
        setError(r.error);
        setPicked(undefined);
        return;
      }
      attemptIds.current.push(r.data.attemptId);
      setFb(r.data);
      if (r.data.correct) setRight((n) => n + 1);
      else {
        if (topicId && sure === 3 && choice !== null) setSureWrong((n) => n + 1);
        if (check.topic && !missed.current.includes(check.topic.id)) missed.current.push(check.topic.id);
      }
    });
  }

  function move(from: number, to: number) {
    if (fb || to < 0 || to >= lines.length) return;
    const nextLines = [...lines];
    const [l] = nextLines.splice(from, 1);
    nextLines.splice(to, 0, l);
    setLines(nextLines);
  }

  function next() {
    if (i + 1 < checks.length) {
      const n = checks[i + 1];
      setI(i + 1);
      setPicked(undefined);
      setFb(null);
      setSure(null);
      setLines(n.kind === "order" ? n.lines : []);
      return;
    }
    start(async () => {
      if (topicId && checkSet) {
        const r = await finishTopicCheck({ topicId, attemptIds: attemptIds.current, checkSet });
        if (!r.ok) {
          setError(r.error);
          return;
        }
        setResult(r.data);
        onFinished?.(r.data);
      } else {
        const r = { right, total: checks.length, missed: missed.current, attemptIds: [...attemptIds.current] };
        setResult(r);
        onFinished?.(r);
      }
    });
  }

  if (result) {
    const good = result.right / Math.max(1, result.total) >= 0.75;
    return (
      <div className="sheet p-6 enter">
        <span className={`stamp ${good ? "text-moss" : "text-red"}`}>
          {result.right}/{result.total} {good ? tr("checks.solid") : tr("checks.again")}
        </span>
        {topicId && (
          <p className="mt-3 text-[15.5px] text-ink-2">
            {good
              ? tr("checks.goodNote")
              : tr("checks.badNote")}
          </p>
        )}
        {topicId && sureWrong > 0 && (
          <p className="mt-2 text-[15px] text-red" data-testid="sure-wrong-summary">
            {tf(lang, "teach.sure.summary", { n: sureWrong })}
          </p>
        )}
      </div>
    );
  }

  if (!check) return null;

  const fillWith = check.kind === "fill" && fb ? check.options[fb.answer] : null;
  const code = check.code ? (fillWith !== null ? check.code.replace(BLANK, fillWith) : check.code) : null;
  const orderShown = check.kind === "order" ? (fb?.order ? fb.order.map((text, j) => ({ id: `ans-${j}`, text })) : lines) : [];

  return (
    <div className="sheet p-5 md:p-6">
      <div className="flex items-center justify-between gap-4">
        <span className="kicker shrink-0">{tr(KIND[check.kind])}</span>
        <span className="flex flex-wrap justify-end gap-1.5" aria-label={tf(lang, "checks.progress", { i: i + 1, n: checks.length })}>
          {checks.map((c, j) => (
            <span
              key={c.id}
              className={`h-[6px] ${checks.length > 6 ? "w-2.5 md:w-4" : "w-5"} border border-ink transition-colors duration-300 ${j < i || (j === i && fb) ? "bg-ink" : j === i ? "bg-red" : "bg-paper"}`}
            />
          ))}
        </span>
      </div>
      <div key={check.id} className="enter">
        {check.topic && <p className="mt-2 text-[13.5px] text-ink-3">{tf(lang, "checks.from", { title: check.topic.title })}</p>}
        <div className="mt-3 text-[17px]">
          <Markdown text={check.prompt} />
        </div>
        {code && <CodeBlock code={code} lang={check.lang} className="mt-3 text-[14.5px]" />}
        {code && check.kind === "predict" && (check.lang === "cpp" || check.lang === "java") && (
          <p className="mt-1.5 text-[13px] text-ink-3">{tr(check.lang === "cpp" ? "checks.platformCpp" : "checks.platformJava")}</p>
        )}
        {check.kind === "fill" && !fb && <p className="mt-2 text-[14px] text-ink-3">{tf(lang, "checks.fillHint", { blank: BLANK })}</p>}

        {topicId && !fb && (
          <div className="mt-4 flex flex-wrap items-center gap-2 text-[14px]" role="group" aria-label={tr("teach.sure.question")} data-testid="how-sure">
            <span className="text-ink-3 mr-1">{tr("teach.sure.question")}</span>
            {([1, 2, 3] as const).map((n) => (
              <button
                key={n}
                type="button"
                aria-pressed={sure === n}
                onClick={() => setSure(sure === n ? null : n)}
                className={`border-[1.5px] border-ink px-2.5 py-1 transition-colors ${sure === n ? "bg-ink text-paper" : "bg-paper hover:bg-paper-2"}`}
              >
                {tr(n === 1 ? "teach.sure.guess" : n === 2 ? "teach.sure.fair" : "teach.sure.sure")}
              </button>
            ))}
          </div>
        )}

        {check.kind === "order" ? (
          <>
            {!fb && <p className="mt-2 text-[14px] text-ink-3">{tr("checks.orderHint")}</p>}
            <ol className="mt-3 grid gap-2" aria-label={tr("checks.orderLabel")}>
              {orderShown.map((l, j) => (
                <li key={l.id} className="flex items-stretch gap-2 min-w-0">
                  <span className="w-6 shrink-0 pt-2 text-right font-mono text-[13px] text-ink-3">{j + 1}</span>
                  <pre className="codeblock flex-1 min-w-0 !my-0 !py-2 whitespace-pre overflow-x-auto text-[14px]">{l.text}</pre>
                  {!fb && (
                    <span className="flex flex-col gap-1">
                      <button
                        type="button"
                        className="btn btn-sm btn-paper !px-2 !py-1"
                        onClick={() => move(j, j - 1)}
                        disabled={j === 0 || pending}
                        aria-label={tf(lang, "checks.moveUp", { n: j + 1 })}
                      >
                        <ArrowUp size={14} aria-hidden />
                      </button>
                      <button
                        type="button"
                        className="btn btn-sm btn-paper !px-2 !py-1"
                        onClick={() => move(j, j + 1)}
                        disabled={j === orderShown.length - 1 || pending}
                        aria-label={tf(lang, "checks.moveDown", { n: j + 1 })}
                      >
                        <ArrowDown size={14} aria-hidden />
                      </button>
                    </span>
                  )}
                </li>
              ))}
            </ol>
            {!fb && (
              <button type="button" className="btn btn-sm mt-4" onClick={() => send(0, lines.map((l) => l.id))} disabled={pending}>
                {tr("checks.checkOrder")}
              </button>
            )}
          </>
        ) : (
          <div className="mt-4 grid gap-2.5">
            {perm.map((orig, pos) => {
              const state = fb ? (orig === fb.answer ? "right" : orig === picked ? "wrong" : undefined) : undefined;
              return (
                <button
                  key={orig}
                  type="button"
                  className={`choice ${check.kind === "predict" || check.kind === "fill" ? "" : "!font-sans !text-[16px]"}`}
                  data-selected={picked === orig}
                  data-state={state}
                  disabled={Boolean(fb) || pending}
                  onClick={() => send(orig)}
                >
                  <span className="letter">{String.fromCharCode(65 + pos)}</span>
                  {check.kind === "predict" || check.kind === "fill" ? (
                    <span>{check.options[orig]}</span>
                  ) : (
                    <span className="prose-inline">
                      <InlineMd text={check.options[orig]} />
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        )}

        {!fb && (
          <button type="button" className="link-quiet text-[14px] mt-4 block" onClick={() => send(null)} disabled={pending}>
            {tr("checks.notSure")}
          </button>
        )}
        {fb && (
          <div className="mt-5 enter">
            <p className={`font-semibold ${fb.correct ? "text-moss" : "text-red"}`}>
              {fb.correct
                ? tr("checks.right")
                : picked === null
                  ? tr("checks.hereAnswer")
                  : check.kind === "order"
                    ? tr("checks.orderWrong")
                    : tf(lang, "checks.itsLetter", { letter: String.fromCharCode(65 + perm.indexOf(fb.answer)) })}
            </p>
            <Markdown text={fb.why} className="mt-1 text-[15.5px] text-ink-2" />
            {topicId && !fb.correct && sure === 3 && picked !== null && (
              <p className="mt-2 text-[14.5px] text-red">{tr("teach.sure.sureWrong")}</p>
            )}
            <button type="button" className="btn btn-sm mt-4" onClick={next} disabled={pending}>
              {i + 1 < checks.length ? tr("checks.next") : doneLabel ?? tr("checks.done")}
            </button>
          </div>
        )}
      </div>
      {error && <p className="mt-3 text-[15px] text-red">{error}</p>}
    </div>
  );
}
