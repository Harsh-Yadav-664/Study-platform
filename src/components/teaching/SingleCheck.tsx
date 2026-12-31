"use client";

import { useEffect, useMemo, useRef, useState, useTransition } from "react";
import { answerTopicCheck, type CheckFeedback } from "@/server/actions/roadmap";
import type { PublicCheck } from "@/server/roadmap";
import { CodeBlock, InlineMd, Markdown } from "../Markdown";
import { optionOrder } from "../roadmap/shuffle";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";

const BLANK = "____";

/**
 * One multiple-choice question outside the scored quick check: "guess first" before the notes, or the
 * question after an explanation. Graded on the server like every check; it never counts toward the topic's score.
 */
export function SingleCheck({
  check,
  mode,
  seed,
  onAnswered,
}: {
  check: PublicCheck;
  mode: "pretest" | "explain";
  seed: string;
  onAnswered?: (correct: boolean) => void;
}) {
  const tr = useT();
  const lang = useLang();
  const shownAt = useRef(0);
  const [picked, setPicked] = useState<number | null | undefined>(undefined);
  const [fb, setFb] = useState<CheckFeedback | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  const perm = useMemo(() => (check.kind !== "order" ? optionOrder(check.options.length, `${seed}:${check.id}`) : []), [check, seed]);
  useEffect(() => {
    shownAt.current = Date.now();
  }, [check.id]);
  if (check.kind === "order") return null;

  function send(choice: number | null) {
    if (fb || pending) return;
    setPicked(choice);
    setError(null);
    start(async () => {
      const r = await answerTopicCheck({ checkId: check.id, choice, timeMs: Math.max(0, Date.now() - shownAt.current), mode });
      if (!r.ok) {
        setError(r.error);
        setPicked(undefined);
        return;
      }
      setFb(r.data);
      onAnswered?.(r.data.correct);
    });
  }

  const fillWith = check.kind === "fill" && fb ? check.options[fb.answer] : null;
  const code = check.code ? (fillWith !== null ? check.code.replace(BLANK, fillWith) : check.code) : null;

  return (
    <div>
      <div className="text-[16.5px]">
        <Markdown text={check.prompt} />
      </div>
      {code && <CodeBlock code={code} lang={check.lang} className="mt-3 text-[14.5px]" />}
      <div className="mt-3 grid gap-2">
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
      {!fb && mode === "explain" && (
        <button type="button" className="link-quiet text-[14px] mt-3 block" onClick={() => send(null)} disabled={pending}>
          {tr("checks.notSure")}
        </button>
      )}
      {fb && (
        <div className="mt-4 enter">
          <p className={`font-semibold ${fb.correct ? "text-moss" : "text-red"}`}>
            {mode === "pretest"
              ? tr(fb.correct ? "teach.guess.right" : "teach.guess.wrong")
              : fb.correct
                ? tr("checks.right")
                : picked === null
                  ? tr("checks.hereAnswer")
                  : tf(lang, "checks.itsLetter", { letter: String.fromCharCode(65 + perm.indexOf(fb.answer)) })}
          </p>
          <Markdown text={fb.why} className="mt-1 text-[15px] text-ink-2" />
        </div>
      )}
      {error && <p className="mt-3 text-[15px] text-red">{error}</p>}
    </div>
  );
}
