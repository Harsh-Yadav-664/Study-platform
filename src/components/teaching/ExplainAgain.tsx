"use client";

import Link from "next/link";
import { useEffect, useRef, useState, useTransition } from "react";
import { explainAgain, getLearnerStyles, rateExplanation, type Explanation, type LearnerStyles } from "@/server/actions/teaching";
import type { ExplainStyle } from "@/server/learner/teaching";
import { useLang, useT } from "@/lib/i18n/client";
import { tf, type DictKey } from "@/lib/i18n";
import { InlineMd, Markdown } from "../Markdown";
import { SingleCheck } from "./SingleCheck";

const STYLES: ExplainStyle[] = ["simpler", "picture", "steps", "real", "mixup", "basics"];
const STYLE_KEY: Record<ExplainStyle, DictKey> = {
  simpler: "teach.style.simpler",
  picture: "teach.style.picture",
  steps: "teach.style.steps",
  real: "teach.style.real",
  mixup: "teach.style.mixup",
  basics: "teach.style.basics",
};

type Phase = "ask" | "yes" | "pick";

/**
 * "Did that click?" after the notes, and if not, "Explain it another way": the learner picks the part that lost
 * them and how to hear it (the way that has worked for them before is picked first). Every explanation ends
 * with "did this one click?" and one quick question. A "still not" offers the next way; after two, the topics
 * it builds on. What clicks is saved, so LogicForge leads with it next time.
 */
export function ExplainAgain({
  topicId,
  covers,
  exclude,
  seed,
  onGotIt,
  focus,
}: {
  topicId: string;
  covers: string[];
  /** This visit's quick-check ids: never used as a worked example or follow-up */
  exclude: string[];
  seed: string;
  /** "Yes, got it": the page can move on to teach-back or the check */
  onGotIt?: () => void;
  /** Open on this point (from "explain a missing point" in teach-back); `n` changes on every request */
  focus?: { point: number; n: number } | null;
}) {
  const tr = useT();
  const lang = useLang();
  const [phase, setPhase] = useState<Phase>("ask");
  const [styles, setStyles] = useState<(LearnerStyles & { suggested: ExplainStyle }) | null>(null);
  const [style, setStyle] = useState<ExplainStyle>("picture");
  const [point, setPoint] = useState<number | null>(null);
  const [confusion, setConfusion] = useState("");
  const [shown, setShown] = useState<Explanation[]>([]);
  const [rated, setRated] = useState<Record<string, boolean>>({});
  const [used, setUsed] = useState<string[]>([]);
  const [stuck, setStuck] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  const root = useRef<HTMLElement>(null);
  // "Explain a missing point" from teach-back: open on that point (state follows the prop, then scroll).
  const [seenFocus, setSeenFocus] = useState(0);
  if (focus && focus.n !== seenFocus) {
    setSeenFocus(focus.n);
    setPhase("pick");
    setPoint(focus.point);
  }
  useEffect(() => {
    if (focus) requestAnimationFrame(() => root.current?.scrollIntoView({ block: "start", behavior: "smooth" }));
  }, [focus]);

  useEffect(() => {
    if (phase !== "pick" || styles) return;
    let live = true;
    getLearnerStyles({ topicId }).then((r) => {
      if (!live || !r.ok) return;
      setStyles(r.data);
      setStyle(r.data.suggested);
      setStuck(r.data.notClickedHere >= 2);
    });
    return () => {
      live = false;
    };
  }, [phase, styles, topicId]);

  function explain(with_: ExplainStyle) {
    setError(null);
    setStyle(with_);
    start(async () => {
      const r = await explainAgain({ topicId, style: with_, point, confusion, exclude: [...exclude, ...used] });
      if (!r.ok) {
        setError(r.error);
        return;
      }
      setShown((s) => [...s, r.data]);
      setUsed((u) => [...u, ...r.data.used, ...(r.data.followUp ? [r.data.followUp.id] : [])]);
      setStuck(r.data.stuck);
    });
  }

  function rate(ex: Explanation, clicked: boolean) {
    setRated((m) => ({ ...m, [ex.eventId]: clicked }));
    start(async () => {
      const r = await rateExplanation({ eventId: ex.eventId, clicked });
      if (r.ok) {
        setStuck(r.data.stuck);
        if (!clicked) setStyle(r.data.next);
      }
    });
  }

  if (phase === "ask" || phase === "yes") {
    return (
      <section className="sheet p-4 md:p-5 mt-8" aria-label={tr("teach.click.question")} data-testid="did-it-click">
        <p className="font-semibold">{tr("teach.click.question")}</p>
        {phase === "ask" ? (
          <div className="mt-3 flex flex-wrap gap-2">
            <button
              type="button"
              className="btn btn-sm"
              onClick={() => {
                setPhase("yes");
                onGotIt?.();
              }}
            >
              {tr("teach.click.yes")}
            </button>
            <button type="button" className="btn btn-sm btn-paper" onClick={() => setPhase("pick")}>
              {tr("teach.click.partly")}
            </button>
            <button type="button" className="btn btn-sm btn-paper" onClick={() => setPhase("pick")}>
              {tr("teach.click.no")}
            </button>
          </div>
        ) : (
          <p className="mt-2 text-[15px] text-ink-2">{tr("teach.click.yesNext")}</p>
        )}
      </section>
    );
  }

  const last = shown[shown.length - 1];
  const waitingOnRating = last && rated[last.eventId] === undefined;

  return (
    <section ref={root} className="sheet p-4 md:p-5 mt-8 scroll-mt-6" aria-label={tr("teach.ex.kicker")} data-testid="explain-again">
      <p className="kicker text-red">{tr("teach.ex.kicker")}</p>

      {shown.map((ex) => (
        <ExplanationCard
          key={ex.eventId}
          ex={ex}
          seed={seed}
          rating={rated[ex.eventId]}
          onRate={(c) => rate(ex, c)}
          pending={pending}
        />
      ))}

      {stuck && last && rated[last.eventId] === false && last.before.length > 0 && (
        <div className="dashed p-3 mt-4 text-[15px]" data-testid="stuck">
          <p>{tr("teach.ex.stuck")}</p>
          <ul className="mt-2 space-y-1">
            {last.before.map((b) => (
              <li key={b.id}>
                <Link href={`/roadmap/${b.id}`} className="link-quiet">
                  {b.title} →
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}

      {!waitingOnRating && (
        <div className={shown.length ? "mt-5 border-t border-dashed border-rule pt-4" : "mt-3"}>
          {shown.length === 0 && (
            <>
              <details open={covers.length <= 6 || point !== null} className="group">
                <summary className="cursor-pointer text-[15px] font-semibold">
                  {tr("teach.ex.which")}{" "}
                  <span className="font-normal text-ink-3">
                    {point === null ? tr("teach.ex.whole") : ""}
                  </span>
                </summary>
                <div className="mt-2 flex flex-wrap gap-2" role="group" aria-label={tr("teach.ex.which")}>
                  <Chip on={point === null} onClick={() => setPoint(null)}>
                    {tr("teach.ex.whole")}
                  </Chip>
                  {covers.map((c, i) => (
                    <Chip key={c} on={point === i} onClick={() => setPoint(i)}>
                      <InlineMd text={c} />
                    </Chip>
                  ))}
                </div>
              </details>
              <label className="block mt-4 text-[15px] font-semibold" htmlFor={`confusion-${topicId}`}>
                {tr("teach.ex.confusion")}
              </label>
              <input
                id={`confusion-${topicId}`}
                className="field mt-1.5 w-full"
                maxLength={500}
                value={confusion}
                placeholder={tr("teach.ex.confusionHint")}
                onChange={(e) => setConfusion(e.target.value)}
              />
            </>
          )}
          {shown.length > 0 && point !== null && covers[point] && (
            <p className="text-[14px] text-ink-3">
              {tr("teach.bi.focusOn")} <InlineMd text={covers[point]} />
            </p>
          )}
          <p className="mt-4 text-[15px] font-semibold">{tr("teach.ex.how")}</p>
          {styles?.proven && shown.length === 0 && (
            <p className="text-[13.5px] text-ink-3 mt-0.5" data-testid="proven">
              {tf(lang, "teach.ex.proven", { style: tr(STYLE_KEY[styles.proven.style]), clicked: styles.proven.clicked, tried: styles.proven.tried })}
            </p>
          )}
          <div className="mt-2 flex flex-wrap gap-2" role="group" aria-label={tr("teach.ex.how")}>
            {STYLES.map((s) => (
              <Chip key={s} on={style === s} onClick={() => setStyle(s)} note={styles?.proven?.style === s ? tr("teach.ex.suggested") : undefined}>
                {tr(STYLE_KEY[s])}
              </Chip>
            ))}
          </div>
          <button type="button" className="btn btn-sm mt-4" onClick={() => explain(style)} disabled={pending} data-testid="explain-go">
            {pending ? tr("teach.ex.loading") : shown.length ? tf(lang, "teach.ex.another", { style: tr(STYLE_KEY[style]) }) : tr("teach.ex.go")}
          </button>
        </div>
      )}
      {error && <p className="mt-3 text-[15px] text-red">{error}</p>}
    </section>
  );
}

function ExplanationCard({
  ex,
  seed,
  rating,
  onRate,
  pending,
}: {
  ex: Explanation;
  seed: string;
  rating: boolean | undefined;
  onRate: (clicked: boolean) => void;
  pending: boolean;
}) {
  const tr = useT();
  return (
    <div className="enter mt-4 border-t border-dashed border-rule pt-4" data-testid="explanation">
      <p className="text-[13px] text-ink-3">
        {tr(STYLE_KEY[ex.style])} · {tr(ex.source === "llm" ? "teach.ex.aiNote" : "teach.ex.builtInNote")}
      </p>
      <Markdown text={ex.markdown} className="mt-2 text-[16.5px] leading-relaxed" />
      {rating === undefined ? (
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <span className="font-semibold text-[15px] mr-1">{tr("teach.ex.didIt")}</span>
          <button type="button" className="btn btn-sm" onClick={() => onRate(true)} disabled={pending} data-testid="clicked-yes">
            {tr("teach.ex.yes")}
          </button>
          <button type="button" className="btn btn-sm btn-paper" onClick={() => onRate(false)} disabled={pending} data-testid="clicked-no">
            {tr("teach.ex.no")}
          </button>
        </div>
      ) : rating ? (
        <>
          <p className="mt-3 text-[14.5px] text-moss">{tr("teach.ex.thanks")}</p>
          {ex.followUp && (
            <div className="mt-4" data-testid="follow-up">
              <p className="kicker">{tr("teach.ex.checkIt")}</p>
              <div className="mt-2">
                <SingleCheck check={ex.followUp} mode="explain" seed={seed} />
              </div>
            </div>
          )}
        </>
      ) : null}
    </div>
  );
}

function Chip({ on, onClick, children, note }: { on: boolean; onClick: () => void; children: React.ReactNode; note?: string }) {
  return (
    <button
      type="button"
      aria-pressed={on}
      onClick={onClick}
      className={`border-[1.5px] border-ink px-3 py-1.5 text-left text-[14.5px] leading-snug transition-colors ${on ? "bg-ink text-paper" : "bg-paper hover:bg-paper-2"}`}
    >
      <span className="prose-inline">{children}</span>
      {note && <span className={`block text-[12px] ${on ? "text-paper/80" : "text-red"}`}>{note}</span>}
    </button>
  );
}
