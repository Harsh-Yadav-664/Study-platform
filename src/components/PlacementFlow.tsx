"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { answerPlacement, startFromZero, startPlacement, type PlacementStep } from "@/server/actions";
import { PlanDoors, RoadmapSwitch } from "@/components/FeatureLinks";
import { CodeBlock } from "./Markdown";

const LETTERS = ["A", "B", "C", "D", "E"];

export function PlacementFlow({ pathTitle }: { pathTitle: string }) {
  const router = useRouter();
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
        <p className="kicker">The 5-minute check · {pathTitle}</p>
        <h1 className="display text-[40px] md:text-[52px] mt-3">
          Let&apos;s find where you <em>really</em> are.
        </h1>
        <div className="mt-6 space-y-3 text-[17.5px] text-ink-2 max-w-[58ch]">
          <p>Up to ten quick questions. They get harder when you&apos;re right and easier when you&apos;re not.</p>
          <p>
            <b className="text-ink">If you don&apos;t know, press &ldquo;I don&apos;t know&rdquo;.</b> A lucky guess puts you ahead of yourself, and then
            everything after feels impossible. That&apos;s the most common reason people quit.
          </p>
        </div>
        <div className="mt-9 flex flex-wrap items-center gap-5">
          <button className="btn text-[17px] px-6 py-3" onClick={begin} disabled={pending}>
            {pending ? "Loading…" : "Start the check"}
          </button>
          <button className="link-quiet" onClick={zero} disabled={pending}>
            I&apos;ve never really coded. Start me at zero.
          </button>
        </div>
        <p className="mt-8 dashed px-4 py-3 text-[16px] max-w-[60ch]">
          Not now?{" "}
          <Link href="/roadmap?view=all" className="link-quiet font-semibold">
            Open the full roadmap instead
          </Link>
          . Every topic is there without the check, and you can take it later.
        </p>
        {error && <p className="mt-5 border-l-4 border-red pl-3">{error}</p>}
      </div>
    );
  }

  if (!shown && step.summary && !answered) {
    const s = step.summary;
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14 enter">
        <p className="kicker">Check done · {step.asked} questions</p>
        <h1 className="display text-[40px] md:text-[48px] mt-3">
          Here&apos;s your <em>starting point.</em>
        </h1>
        <div className="mt-8 grid grid-cols-3 gap-4">
          <Stat n={s.shaky} label="look familiar" sw="sw-shaky" />
          <Stat n={s.notLearned} label="to learn" sw="sw-not_learned" />
          <Stat n={s.known} label="proven" sw="sw-known" />
        </div>
        <p className="mt-8 text-[17.5px] text-ink-2 max-w-[60ch]">
          {s.shaky > 0 && (
            <>
              Familiar skills are yellow until you <b className="text-ink">prove them</b> with two solo questions. Pass, and you skip that lesson.{" "}
            </>
          )}
          {s.startSkill ? (
            <>
              You&apos;ll start learning at <b className="text-ink">{s.startSkill}</b>.
            </>
          ) : (
            "You already cover this path. Prove it, then try the interview room."
          )}
        </p>
        <div className="mt-9 flex gap-4">
          <Link href="/today" className="btn text-[17px] px-6 py-3" onClick={() => router.refresh()}>
            See today&apos;s plan
          </Link>
          <Link href="/map" className="btn btn-paper">
            Look at the map
          </Link>
        </div>
        <div className="mt-12">
          <h2 className="display text-[28px] md:text-[32px]">
            Your path, <em>or the whole thing.</em>
          </h2>
          <p className="mt-2 text-[16.5px] text-ink-2">The full roadmap stays open. Switch back to it any time from the Roadmap tab.</p>
          <div className="mt-4">
            <RoadmapSwitch current={null} placed />
          </div>
          <div className="mt-4">
            <PlanDoors withRoadmap={false} />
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
        <p className="kicker">Question {step.asked + (answered ? 0 : 1)} of up to {step.maxQuestions}</p>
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
              {choice === null ? "Pick one" : `Lock in ${LETTERS[choice]}`}
            </button>
            <button className="link-quiet" disabled={pending} onClick={() => answer(null)}>
              I don&apos;t know
            </button>
          </div>
        ) : (
          <div className="mt-6 enter">
            <p className="flex items-center gap-3">
              {fb.skipped ? (
                <span className="stamp text-ink-3">Skipped</span>
              ) : fb.correct ? (
                <span className="stamp text-moss">Right</span>
              ) : (
                <span className="stamp text-red">Not quite</span>
              )}
            </p>
            <p className="mt-3 text-[16px] text-ink-2 max-w-[64ch]">{fb.explanation}</p>
            <button className="btn btn-ink mt-5" onClick={next}>
              {step.question ? "Next question" : "See my starting point"}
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
