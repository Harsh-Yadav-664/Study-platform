"use client";

import { useEffect, useState, useTransition } from "react";
import { teachBack, teachbackMode, type TeachbackResult } from "@/server/actions/teaching";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";
import { InlineMd, Markdown } from "../Markdown";

/**
 * Feynman's test: explain the topic in your own words. With an AI model the explanation is marked against the
 * topic's points (what's covered, missing or wrong, and the one point to fix first). Without one, the learner
 * explains it without looking and ticks the points they managed. A weak teach-back brings the topic back sooner.
 */
export function TeachBack({ topicId, covers, onExplainPoint }: { topicId: string; covers: string[]; onExplainPoint?: (i: number) => void }) {
  const tr = useT();
  const lang = useLang();
  const [ai, setAi] = useState<boolean | null>(null);
  const [self, setSelf] = useState(false);
  const [text, setText] = useState("");
  const [ticked, setTicked] = useState<number[]>([]);
  const [res, setRes] = useState<TeachbackResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  useEffect(() => {
    let live = true;
    teachbackMode().then((r) => live && setAi(r.ok ? r.data.ai : false));
    return () => {
      live = false;
    };
  }, []);

  const selfMode = self || ai === false;

  function submit() {
    setError(null);
    start(async () => {
      const r = await teachBack(selfMode ? { topicId, ticked } : { topicId, text });
      if (!r.ok) {
        setError(r.error);
        return;
      }
      setRes(r.data);
    });
  }

  if (ai === null) return null;

  return (
    <section className="sheet p-4 md:p-5 mt-8" aria-label={tr("teach.back.kicker")} data-testid="teach-back">
      <p className="kicker">{tr("teach.back.kicker")}</p>
      <p className="mt-1 text-[15px] text-ink-2">{tr("teach.back.intro")}</p>

      {res ? (
        <div className="enter mt-4">
          <p className={`font-semibold ${res.passed ? "text-moss" : "text-red"}`}>
            {tf(lang, "teach.back.covered", { n: res.covered.length, total: res.total })}
          </p>
          <p className="mt-1 text-[15px] text-ink-2">{tr(res.passed ? "teach.back.passed" : "teach.back.notYet")}</p>
          {res.feedback && <Markdown text={res.feedback} className="mt-3 text-[15.5px]" />}
          <ul className="mt-3 space-y-1.5 text-[14.5px]">
            {covers.map((c, i) => {
              const state = res.wrong.includes(i) ? "wrong" : res.covered.includes(i) ? "ok" : "missing";
              return (
                <li key={c} className="flex flex-wrap items-baseline gap-2">
                  <span className={state === "ok" ? "text-moss" : "text-red"} aria-hidden>
                    {state === "ok" ? "✓" : "○"}
                  </span>
                  <span className="prose-inline flex-1 min-w-[180px]">
                    <InlineMd text={c} />
                  </span>
                  {state !== "ok" && (
                    <>
                      <span className="text-[12.5px] text-ink-3">{tr(state === "wrong" ? "teach.back.wrong" : "teach.back.missing")}</span>
                      {onExplainPoint && (
                        <button type="button" className="link-quiet text-[13px]" onClick={() => onExplainPoint(i)}>
                          {tr("teach.back.explainMissing")}
                        </button>
                      )}
                    </>
                  )}
                </li>
              );
            })}
          </ul>
          <button
            type="button"
            className="btn btn-sm btn-paper mt-4"
            onClick={() => {
              setRes(null);
              setTicked([]);
            }}
          >
            {tr("teach.back.again")}
          </button>
        </div>
      ) : selfMode ? (
        <div className="mt-3">
          <p className="text-[15px]">{tr("teach.back.selfIntro")}</p>
          <ul className="mt-2 space-y-1.5">
            {covers.map((c, i) => (
              <li key={c}>
                <label className="flex items-start gap-2 text-[15px] cursor-pointer">
                  <input
                    type="checkbox"
                    className="mt-1"
                    checked={ticked.includes(i)}
                    onChange={(e) => setTicked((t) => (e.target.checked ? [...t, i] : t.filter((x) => x !== i)))}
                  />
                  <span className="prose-inline">
                    <InlineMd text={c} />
                  </span>
                </label>
              </li>
            ))}
          </ul>
          <button type="button" className="btn btn-sm mt-4" onClick={submit} disabled={pending} data-testid="teach-self-done">
            {tr("teach.back.selfDone")}
          </button>
        </div>
      ) : (
        <div className="mt-3">
          <textarea
            className="field w-full min-h-[110px]"
            maxLength={2000}
            value={text}
            placeholder={tr("teach.back.placeholder")}
            onChange={(e) => setText(e.target.value)}
            aria-label={tr("teach.back.kicker")}
          />
          <div className="mt-3 flex flex-wrap items-center gap-4">
            <button type="button" className="btn btn-sm" onClick={submit} disabled={pending || text.trim().length === 0}>
              {pending ? tr("teach.back.checking") : tr("teach.back.check")}
            </button>
            <button type="button" className="link-quiet text-[13.5px]" onClick={() => setSelf(true)}>
              {tr("teach.back.useSelf")}
            </button>
          </div>
        </div>
      )}
      {error && <p className="mt-3 text-[15px] text-red">{error}</p>}
    </section>
  );
}
