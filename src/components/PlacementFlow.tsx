"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { answerPlacement, startFromZero, startPlacement, type PlacementStep } from "@/server/actions";
import { PlanDoors, RoadmapSwitch } from "@/components/FeatureLinks";
import { CodeBlock } from "./Markdown";
import { tf } from "@/lib/i18n";
import { useLang, useT } from "@/lib/i18n/client";

const LETTERS = ["A", "B", "C", "D", "E"];

export function PlacementFlow({ pathTitle }: { pathTitle: string }) {
  const router = useRouter();
  const t = useT();
  const lang = useLang();
  const [step, setStep] = useState<PlacementStep | null>(null);
  const [shown, setShown] = useState<PlacementStep["question"]>(null);
  const [choice, setChoice] = useState<number | null>(null);
  const [answered, setAnswered] = useState<{ choice: number | null; fb: NonNullable<PlacementStep["feedback"]> } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  const begin = () =>
    start(async () => {
      const r = await startPlacement();
      if (!r.ok) return setError(r.error);
      setStep(r.data);
      setShown(r.data.question);
    });

  const zero = () =>
    start(async () => {
      const r = await startFromZero();
      if (!r.ok) return setError(r.error);
      router.push("/today");
      router.refresh();
    });

  const answer = (c: number | null) =>
    start(async () => {
      if (!step || !shown) return;
      const r = await answerPlacement({ runId: step.runId, itemId: shown.id, choice: c });
      if (!r.ok) return setError(r.error);
      setStep(r.data);
      setAnswered({ choice: c, fb: r.data.feedback! });
    });

  const next = () => {
    setAnswered(null);
    setChoice(null);
    setShown(step?.question ?? null);
  };

  if (!step) {
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14 enter">
        <p className="kicker">{tf(lang, "check.kicker", { path: pathTitle })}</p>
        <h1 className="display text-[40px] md:text-[52px] mt-3">
          {t("check.heading")} <em>{t("check.headingEm")}</em> {t("check.headingEnd")}
        </h1>
        <div className="mt-6 space-y-3 text-[17.5px] text-ink-2 max-w-[58ch]">
          <p>{t("check.how")}</p>
          <p>
            <b className="text-ink">{t("check.honestBold")}</b> {t("check.honest")}
          </p>
        </div>
        <div className="mt-9 flex flex-wrap items-center gap-5">
          <button className="btn text-[17px] px-6 py-3" onClick={begin} disabled={pending}>
            {pending ? t("check.loading") : t("check.start")}
          </button>
          <button className="link-quiet" onClick={zero} disabled={pending}>
            {t("check.zero")}
          </button>
        </div>
        <p className="mt-8 dashed px-4 py-3 text-[16px] max-w-[60ch]">
          {t("check.notNow")}{" "}
          <Link href="/roadmap?view=all" className="link-quiet font-semibold">
            {t("check.notNowLink")}
          </Link>
          {t("check.notNowEnd")}
        </p>
        {error && <p className="mt-5 border-l-4 border-red pl-3">{error}</p>}
      </div>
    );
  }

  if (!shown && step.summary && !answered) {
    const s = step.summary;
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14 enter">
        <p className="kicker">{tf(lang, "check.doneKicker", { n: step.asked })}</p>
        <h1 className="display text-[40px] md:text-[48px] mt-3">
          {t("check.doneHeading")} <em>{t("check.doneHeadingEm")}</em>
        </h1>
        <div className="mt-8 grid grid-cols-3 gap-4">
          <Stat n={s.shaky} label={t("check.familiar")} sw="sw-shaky" />
          <Stat n={s.notLearned} label={t("check.toLearn")} sw="sw-not_learned" />
          <Stat n={s.known} label={t("check.proven")} sw="sw-known" />
        </div>
        <p className="mt-8 text-[17.5px] text-ink-2 max-w-[60ch]">
          {s.shaky > 0 && (
            <>
              {t("check.familiarNote")}{" "}
            </>
          )}
          {s.startSkill ? (
            <>
              {t("check.startAt")} <b className="text-ink">{s.startSkill}</b>.
            </>
          ) : (
            t("check.covered")
          )}
        </p>
        <div className="mt-9 flex gap-4">
          <Link href="/today" className="btn text-[17px] px-6 py-3" onClick={() => router.refresh()}>
            {t("check.seeToday")}
          </Link>
          <Link href="/map" className="btn btn-paper">
            {t("check.seeMap")}
          </Link>
        </div>
        <div className="mt-12">
          <h2 className="display text-[28px] md:text-[32px]">
            {t("check.pathHeading")} <em>{t("check.pathHeadingEm")}</em>
          </h2>
          <p className="mt-2 text-[16.5px] text-ink-2">{t("check.pathBody")}</p>
          <div className="mt-4">
            <RoadmapSwitch current={null} placed lang={lang} />
          </div>
          <div className="mt-4">
            <PlanDoors withRoadmap={false} lang={lang} />
          </div>
        </div>
      </div>
    );
  }

  const q = shown;
  if (!q || q.kind !== "mcq") return null;
  const progress = Math.min(1, (step.asked + (answered ? 0 : 0)) / step.maxQuestions);
  const fb = answered?.fb;

  return (
    <div className="mx-auto max-w-[820px] px-5 md:px-8 py-10">
      <div className="flex items-center gap-4">
        <p className="kicker">{tf(lang, "check.question", { n: step.asked + (answered ? 0 : 1), max: step.maxQuestions })}</p>
        <div className="meter flex-1 max-w-[240px]">
          <i style={{ width: `${progress * 100}%`, background: "var(--color-ink)" }} />
        </div>
      </div>
      <div key={q.id} className="enter">
        <p className="mt-6 text-[19px] leading-relaxed max-w-[64ch] whitespace-pre-line">{q.prompt}</p>
        {q.code && <CodeBlock code={q.code} className="mt-4" />}
        <div className="mt-5 grid sm:grid-cols-2 gap-3">
          {q.options.map((o, i) => (
            <button
              key={i}
              className="choice"
              data-selected={choice === i && !fb}
              data-state={fb ? (i === fb.correctChoice ? "right" : i === answered?.choice ? "wrong" : undefined) : undefined}
              disabled={Boolean(fb) || pending}
              onClick={() => setChoice(i)}
            >
              <span className="letter">{LETTERS[i]}</span>
              <span className="pt-0.5">{o}</span>
            </button>
          ))}
        </div>
        {!fb ? (
          <div className="mt-6 flex flex-wrap items-center gap-5">
            <button className="btn" disabled={choice === null || pending} onClick={() => answer(choice)}>
              {choice === null ? t("check.pick") : tf(lang, "check.lockIn", { letter: LETTERS[choice] })}
            </button>
            <button className="link-quiet" disabled={pending} onClick={() => answer(null)}>
              {t("check.dontKnow")}
            </button>
          </div>
        ) : (
          <div className="mt-6 enter">
            <p className="flex items-center gap-3">
              {fb.skipped ? (
                <span className="stamp text-ink-3">{t("check.skipped")}</span>
              ) : fb.correct ? (
                <span className="stamp text-moss">{t("check.right")}</span>
              ) : (
                <span className="stamp text-red">{t("check.notQuite")}</span>
              )}
            </p>
            <p className="mt-3 text-[16px] text-ink-2 max-w-[64ch]">{fb.explanation}</p>
            <button className="btn btn-ink mt-5" onClick={next}>
              {step.question ? t("check.nextQuestion") : t("check.seeStart")}
            </button>
          </div>
        )}
      </div>
      {error && <p className="mt-5 border-l-4 border-red pl-3">{error}</p>}
    </div>
  );
}

function Stat({ n, label, sw }: { n: number; label: string; sw: string }) {
  return (
    <div className="sheet p-4">
      <span className={`sw ${sw}`} />
      <p className="display text-[40px] mt-1">{n}</p>
      <p className="text-[14.5px] text-ink-2">{label}</p>
    </div>
  );
}
