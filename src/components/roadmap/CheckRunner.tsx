"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import { answerTopicCheck, finishTopicCheck, type CheckFeedback, type TopicCheckResult } from "@/server/actions/roadmap";
import type { PublicCheck } from "@/server/roadmap";
import { CodeBlock, Markdown } from "../Markdown";

const KIND: Record<PublicCheck["kind"], string> = {
  predict: "Predict the output",
  concept: "Concept",
  review: "AI code review",
};

/**
 * One question at a time, graded on the server, with the reason shown right after.
 * "Not sure, show me" is always there: it counts as a miss and teaches anyway.
 */
export function CheckRunner({
  checks,
  topicId,
  onFinished,
  doneLabel = "Done",
}: {
  checks: PublicCheck[];
  /** When set, the run is scored as this topic's quick check */
  topicId?: string;
  onFinished?: (r: TopicCheckResult | { right: number; total: number }) => void;
  doneLabel?: string;
}) {
  const attemptIds = useRef<string[]>([]);
  const shownAt = useRef(0);
  useEffect(() => {
    shownAt.current = Date.now();
  }, []);
  const [i, setI] = useState(0);
  const [picked, setPicked] = useState<number | null | undefined>(undefined);
  const [fb, setFb] = useState<CheckFeedback | null>(null);
  const [right, setRight] = useState(0);
  const [result, setResult] = useState<TopicCheckResult | { right: number; total: number } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  const check = checks[i];

  function answer(choice: number | null) {
    if (fb || pending) return;
    setPicked(choice);
    setError(null);
    start(async () => {
      const r = await answerTopicCheck({ checkId: check.id, choice, timeMs: Date.now() - shownAt.current });
      if (!r.ok) {
        setError(r.error);
        setPicked(undefined);
        return;
      }
      attemptIds.current.push(r.data.attemptId);
      setFb(r.data);
      if (r.data.correct) setRight((n) => n + 1);
    });
  }

  function next() {
    if (i + 1 < checks.length) {
      setI(i + 1);
      setPicked(undefined);
      setFb(null);
      shownAt.current = Date.now();
      return;
    }
    start(async () => {
      if (topicId) {
        const r = await finishTopicCheck({ topicId, attemptIds: attemptIds.current });
        if (!r.ok) {
          setError(r.error);
          return;
        }
        setResult(r.data);
        onFinished?.(r.data);
      } else {
        const r = { right, total: checks.length };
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
          {result.right}/{result.total} {good ? "solid" : "worth another look"}
        </span>
        {topicId && (
          <p className="mt-3 text-[14.5px] text-ink-2">
            {good
              ? "This comes back for a short recall before you'd forget it."
              : "Re-read the parts you missed. It comes back sooner, which is where it sticks."}
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="sheet p-5 md:p-6">
      <div className="flex items-center justify-between gap-4">
        <span className="kicker">{KIND[check.kind]}</span>
        <span className="flex gap-1.5" aria-label={`Question ${i + 1} of ${checks.length}`}>
          {checks.map((c, j) => (
            <span
              key={c.id}
              className={`h-[6px] w-5 border border-ink transition-colors duration-300 ${j < i || (j === i && fb) ? "bg-ink" : j === i ? "bg-red" : "bg-white"}`}
            />
          ))}
        </span>
      </div>
      <div key={check.id} className="enter">
        <div className="mt-3 text-[16px]">
          <Markdown text={check.prompt} />
        </div>
        {check.code && <CodeBlock code={check.code} className="mt-3 text-[13.5px]" />}
        <div className="mt-4 grid gap-2.5">
          {check.options.map((o, j) => {
            const state = fb ? (j === fb.answer ? "right" : j === picked ? "wrong" : undefined) : undefined;
            return (
              <button
                key={j}
                type="button"
                className="choice"
                data-selected={picked === j}
                data-state={state}
                disabled={Boolean(fb) || pending}
                onClick={() => answer(j)}
              >
                <span className="letter">{String.fromCharCode(65 + j)}</span>
                <span>{o}</span>
              </button>
            );
          })}
        </div>
        {!fb && (
          <button type="button" className="link-quiet text-[13px] mt-4" onClick={() => answer(null)} disabled={pending}>
            Not sure, show me
          </button>
        )}
        {fb && (
          <div className="mt-5 enter">
            <p className={`font-semibold ${fb.correct ? "text-moss" : "text-red"}`}>
              {fb.correct ? "Right." : picked === null ? "Here's the answer." : `It's ${String.fromCharCode(65 + fb.answer)}.`}
            </p>
            <Markdown text={fb.why} className="mt-1 text-[14.5px] text-ink-2" />
            <button type="button" className="btn btn-sm mt-4" onClick={next} disabled={pending}>
              {i + 1 < checks.length ? "Next" : doneLabel}
            </button>
          </div>
        )}
      </div>
      {error && <p className="mt-3 text-[14px] text-red">{error}</p>}
    </div>
  );
}
