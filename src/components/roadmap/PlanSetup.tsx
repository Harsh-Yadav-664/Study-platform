"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { saveStudyPlan } from "@/server/actions/roadmap";
import type { TrackId } from "@/content/tracks";
import type { Goal } from "@/server/learner/studyPlan";

export const DAY_PRESETS = [3, 7, 14, 30, 90];
export const MIN_PRESETS = [30, 60, 120, 240];
export const GOAL_TEXT: Record<Goal, { title: string; note: string }> = {
  basics: { title: "Basics", note: "The core you need to build with confidence" },
  interview: { title: "Interview ready", note: "Basics plus everything interviews ask" },
  mastery: { title: "Mastery", note: "All of it, the deepest parts included" },
};

export function PlanSetup({
  track,
  initial,
}: {
  track: TrackId;
  initial: { goal: Goal; source: "mine" | "everyone"; days: number; minutesPerDay: number } | null;
}) {
  const router = useRouter();
  const [goal, setGoal] = useState<Goal>(initial?.goal ?? "interview");
  const [source, setSource] = useState<"mine" | "everyone">(initial?.source ?? "mine");
  const [days, setDays] = useState(initial?.days ?? 30);
  const [minutes, setMinutes] = useState(initial?.minutesPerDay ?? 60);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  function save() {
    setError(null);
    start(async () => {
      const r = await saveStudyPlan({ track, goal, source, days, minutesPerDay: minutes });
      if (!r.ok) setError(r.error);
      else router.refresh();
    });
  }

  return (
    <div className="sheet p-5 md:p-6 space-y-6">
      <fieldset>
        <legend className="kicker">Goal</legend>
        <div className="mt-2 grid sm:grid-cols-3 gap-2.5">
          {(Object.keys(GOAL_TEXT) as Goal[]).map((g) => (
            <button key={g} type="button" className="choice !font-sans !text-[14px] flex-col !gap-0.5" data-selected={goal === g} onClick={() => setGoal(g)}>
              <b>{GOAL_TEXT[g].title}</b>
              <span className="text-ink-3 text-[13px]">{GOAL_TEXT[g].note}</span>
            </button>
          ))}
        </div>
      </fieldset>

      <div className="grid sm:grid-cols-2 gap-6">
        <fieldset>
          <legend className="kicker">Days you have</legend>
          <div className="mt-2 flex flex-wrap gap-2 items-center">
            {DAY_PRESETS.map((d) => (
              <button key={d} type="button" className={`btn btn-sm ${days === d ? "" : "btn-paper"}`} onClick={() => setDays(d)}>
                {d}
              </button>
            ))}
            <input
              aria-label="Days, custom"
              className="field !w-[84px] !py-[7px]"
              type="number"
              min={1}
              max={365}
              value={days}
              onChange={(e) => setDays(Math.max(1, Math.min(365, Number(e.target.value) || 1)))}
            />
          </div>
        </fieldset>
        <fieldset>
          <legend className="kicker">Minutes a day</legend>
          <div className="mt-2 flex flex-wrap gap-2 items-center">
            {MIN_PRESETS.map((m) => (
              <button key={m} type="button" className={`btn btn-sm ${minutes === m ? "" : "btn-paper"}`} onClick={() => setMinutes(m)}>
                {m >= 60 ? `${m / 60} h` : `${m}`}
              </button>
            ))}
            <input
              aria-label="Minutes a day, custom"
              className="field !w-[84px] !py-[7px]"
              type="number"
              min={15}
              max={600}
              step={15}
              value={minutes}
              onChange={(e) => setMinutes(Math.max(15, Math.min(600, Number(e.target.value) || 15)))}
            />
          </div>
        </fieldset>
      </div>

      <fieldset>
        <legend className="kicker">Path</legend>
        <div className="mt-2 grid sm:grid-cols-2 gap-2.5">
          <button type="button" className="choice !font-sans !text-[14px] flex-col !gap-0.5" data-selected={source === "mine"} onClick={() => setSource("mine")}>
            <b>Fitted to me</b>
            <span className="text-ink-3 text-[13px]">Skim what you&apos;ve proven, spend the time on the rest</span>
          </button>
          <button type="button" className="choice !font-sans !text-[14px] flex-col !gap-0.5" data-selected={source === "everyone"} onClick={() => setSource("everyone")}>
            <b>Full roadmap</b>
            <span className="text-ink-3 text-[13px]">Every topic in order, the same for everyone</span>
          </button>
        </div>
      </fieldset>

      <div className="flex flex-wrap items-center gap-4">
        <button type="button" className="btn" onClick={save} disabled={pending}>
          {initial ? "Rebuild my plan" : "Build my plan"}
        </button>
        <p className="text-[13px] text-ink-3">Day 1 starts today. Rebuilding starts the count again.</p>
      </div>
      {error && <p className="text-[14px] text-red">{error}</p>}
    </div>
  );
}
