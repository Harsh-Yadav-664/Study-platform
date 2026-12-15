"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { analyzeJob, buildJobPlan, type JobAnalysis } from "@/server/actions/job";
import { dropStudyPlan } from "@/server/actions/roadmap";
import type { Goal } from "@/server/learner/studyPlan";
import { DAY_PRESETS, GOAL_TEXT, MIN_PRESETS } from "./PlanSetup";

const MAX = 12_000;

const STATE_TEXT = { done: "done", known: "you know this", new: "" } as const;

/**
 * Paste a job ad → what it asks for, what you already cover, what's not taught here →
 * a plan for the gap. The pasted text stays in this box; only the chosen areas are saved.
 */
export function JobPlanner({ hasPlan }: { hasPlan: boolean }) {
  const router = useRouter();
  const [text, setText] = useState("");
  const [result, setResult] = useState<JobAnalysis | null>(null);
  const [picked, setPicked] = useState<Set<string>>(new Set());
  const [goal, setGoal] = useState<Goal>("interview");
  const [days, setDays] = useState(30);
  const [minutes, setMinutes] = useState(60);
  const [label, setLabel] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const [pending, start] = useTransition();

  function analyze() {
    setError(null);
    setSaved(null);
    start(async () => {
      const r = await analyzeJob({ text });
      if (!r.ok) {
        setError(r.error);
        return;
      }
      setResult(r.data);
      // Start with every area that still has something to learn.
      setPicked(new Set(r.data.areas.filter((a) => a.covered < a.total).map((a) => a.id)));
    });
  }

  function toggle(id: string) {
    setPicked((p) => {
      const n = new Set(p);
      if (n.has(id)) n.delete(id);
      else n.add(id);
      return n;
    });
  }

  function build() {
    setError(null);
    start(async () => {
      const r = await buildJobPlan({
        areaIds: [...picked],
        goal,
        days,
        minutesPerDay: minutes,
        label: label.trim() ? label.trim() : undefined,
      });
      if (!r.ok) setError(r.error);
      else {
        setSaved(`Plan saved with ${r.data.topics} topics. It's on Today from now on.`);
        router.refresh();
      }
    });
  }

  function drop() {
    start(async () => {
      const r = await dropStudyPlan({ key: "jd" });
      if (!r.ok) setError(r.error);
      else router.refresh();
    });
  }

  return (
    <div className="space-y-8">
      <div className="sheet p-5 md:p-6">
        <label htmlFor="jd-text" className="kicker">
          Job description
        </label>
        <textarea
          id="jd-text"
          className="field mt-2 !h-[200px] font-sans text-[15.5px] leading-relaxed resize-y"
          placeholder="Paste the requirements part of a job ad here."
          value={text}
          maxLength={MAX}
          onChange={(e) => setText(e.target.value)}
        />
        <div className="mt-3 flex flex-wrap items-center gap-4">
          <button type="button" className="btn" onClick={analyze} disabled={pending || text.trim().length < 40}>
            {result ? "Read it again" : "Find my gaps"}
          </button>
          <p className="text-[14px] text-ink-3">
            Read with a fixed word list on our server, then thrown away. It isn&apos;t saved or sent to an AI.
          </p>
          {hasPlan && !result && (
            <button type="button" className="link-quiet text-[14px] ml-auto" onClick={drop} disabled={pending}>
              Drop my job plan
            </button>
          )}
        </div>
      </div>

      {result && (
        <section className="space-y-6">
          {result.areas.length === 0 ? (
            <p className="dashed p-5 text-[16px]">
              Nothing in that text matches what we teach yet. Try pasting the skills or requirements section.
            </p>
          ) : (
            <div>
              <h2 className="display text-[26px]">
                It asks for {result.areas.length} thing{result.areas.length > 1 ? "s" : ""} we teach.{" "}
                <em>Pick what goes in your plan.</em>
              </h2>
              <ul className="mt-4 space-y-3">
                {result.areas.map((a) => {
                  const pct = a.total ? Math.round((a.covered / a.total) * 100) : 0;
                  const on = picked.has(a.id);
                  return (
                    <li key={a.id} className="sheet-soft p-4">
                      <div className="flex items-start gap-3">
                        <input
                          id={`area-${a.id}`}
                          type="checkbox"
                          className="mt-1.5 accent-[var(--color-red)]"
                          checked={on}
                          onChange={() => toggle(a.id)}
                        />
                        <div className="flex-1 min-w-0">
                          <label htmlFor={`area-${a.id}`} className="font-semibold text-[16.5px] cursor-pointer">
                            {a.label}
                          </label>
                          <p className="font-mono text-[12.5px] text-ink-3 mt-0.5">matched: {a.hits.join(", ")}</p>
                          <div className="mt-2 max-w-[360px]">
                            <div className="meter">
                              <i style={{ width: `${pct}%` }} />
                            </div>
                            <p className="mt-1 font-mono text-[13px] text-ink-3">
                              {a.covered} of {a.total} covered
                            </p>
                          </div>
                          <details className="mt-2">
                            <summary className="text-[14px] link-quiet cursor-pointer">What this covers</summary>
                            <ul className="mt-2 text-[15px] space-y-1">
                              {a.topics.map((t) => (
                                <li key={t.id} className="flex gap-2 items-baseline">
                                  <span className={`sw sw-${t.state === "new" ? "new" : t.state === "done" ? "done" : "skip"}`} aria-hidden />
                                  <Link href={`/roadmap/${t.id}`} className="hover:text-red transition-colors">
                                    {t.title}
                                  </Link>
                                  <span className="font-mono text-[12.5px] text-ink-4">
                                    {t.trackTitle}
                                    {STATE_TEXT[t.state] ? ` · ${STATE_TEXT[t.state]}` : ""}
                                  </span>
                                </li>
                              ))}
                              {a.skills.map((s) => (
                                <li key={s.id} className="flex gap-2 items-baseline">
                                  <span className={`sw sw-${s.status === "known" ? "done" : "new"}`} aria-hidden />
                                  <Link href={`/learn/${s.id}`} className="hover:text-red transition-colors">
                                    {s.title}
                                  </Link>
                                  <span className="font-mono text-[12.5px] text-ink-4">practice{s.status === "known" ? " · proven" : ""}</span>
                                </li>
                              ))}
                            </ul>
                          </details>
                        </div>
                      </div>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}

          {(result.untaught.length > 0 || result.pending.length > 0) && (
            <div className="dashed p-5">
              <p className="kicker">Not taught here yet</p>
              <p className="text-[15px] text-ink-2 mt-1">The ad asks for these too. Plan time for them elsewhere.</p>
              <ul className="mt-3 flex flex-wrap gap-2">
                {[...result.pending, ...result.untaught].map((u) => (
                  <li key={u.id} className="tag" title={`matched: ${u.hits.join(", ")}`}>
                    {u.label}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.areas.length > 0 && (
            <div className="sheet p-5 md:p-6 space-y-6">
              <fieldset>
                <legend className="kicker">How deep</legend>
                <div className="mt-2 grid sm:grid-cols-3 gap-2.5">
                  {(Object.keys(GOAL_TEXT) as Goal[]).map((g) => (
                    <button key={g} type="button" className="choice !font-sans !text-[15px] flex-col !gap-0.5" data-selected={goal === g} onClick={() => setGoal(g)}>
                      <b>{GOAL_TEXT[g].title}</b>
                      <span className="text-ink-3 text-[14px]">{GOAL_TEXT[g].note}</span>
                    </button>
                  ))}
                </div>
              </fieldset>
              <div className="grid sm:grid-cols-2 gap-6">
                <fieldset>
                  <legend className="kicker">Days until the interview</legend>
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
              <div>
                <label htmlFor="jd-label" className="kicker">
                  Name it (optional)
                </label>
                <input
                  id="jd-label"
                  className="field mt-2 max-w-[360px]"
                  placeholder="e.g. Backend role at Acme"
                  maxLength={60}
                  value={label}
                  onChange={(e) => setLabel(e.target.value)}
                />
              </div>
              <div className="flex flex-wrap items-center gap-4">
                <button type="button" className="btn" onClick={build} disabled={pending || picked.size === 0}>
                  {hasPlan ? "Replace my job plan" : "Build a plan for this job"}
                </button>
                <p className="text-[14px] text-ink-3">
                  {picked.size} area{picked.size === 1 ? "" : "s"} · it runs next to your other plans on Today.
                </p>
              </div>
            </div>
          )}
        </section>
      )}

      {error && <p className="text-[15px] text-red">{error}</p>}
      {saved && <p className="text-[15px] font-semibold">{saved}</p>}
    </div>
  );
}
