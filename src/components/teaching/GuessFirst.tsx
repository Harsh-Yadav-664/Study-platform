"use client";

import { useState } from "react";
import type { PublicCheck } from "@/server/roadmap";
import { useT } from "@/lib/i18n/client";
import { SingleCheck } from "./SingleCheck";

/** "Guess first": one question before the notes on a topic the learner hasn't opened yet (pretesting effect). */
export function GuessFirst({ check, seed }: { check: PublicCheck; seed: string }) {
  const tr = useT();
  const [hidden, setHidden] = useState(false);
  if (hidden) return null;
  return (
    <section className="dashed p-4 md:p-5 mt-6" aria-label={tr("teach.guess.kicker")} data-testid="guess-first">
      <div className="flex items-baseline justify-between gap-3">
        <p className="kicker text-red">{tr("teach.guess.kicker")}</p>
        <button type="button" className="link-quiet text-[13.5px]" onClick={() => setHidden(true)}>
          {tr("teach.guess.skip")}
        </button>
      </div>
      <p className="mt-1 text-[14.5px] text-ink-2">{tr("teach.guess.intro")}</p>
      <div className="mt-3">
        <SingleCheck check={check} mode="pretest" seed={seed} />
      </div>
    </section>
  );
}
