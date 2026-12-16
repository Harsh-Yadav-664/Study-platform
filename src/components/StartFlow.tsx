"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { authClient } from "@/lib/auth-client";
import { saveSetup } from "@/server/actions";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import type { PathId } from "@/content/schema";

const NEXT_LABEL = {
  "/check": "Next: the 5-minute check",
  "/plan/job": "Next: paste the job ad",
  "/plan": "Next: plan my time",
  "/roadmap": "Next: open the roadmap",
} as const;

const MINUTES = [
  { v: 15, label: "15 min", note: "a commute" },
  { v: 30, label: "30 min", note: "steady" },
  { v: 45, label: "45 min", note: "serious" },
  { v: 90, label: "90 min", note: "placement crunch" },
];

export function StartFlow({
  paths,
  hasSession,
  next = "/check",
}: {
  paths: { id: PathId; title: string; blurb: string; skills: number }[];
  hasSession: boolean;
  /** Where to go after setup: the check by default, or the job-ad planner, plans or roadmap. */
  next?: "/check" | "/plan/job" | "/plan" | "/roadmap";
}) {
  const router = useRouter();
  const [pathId, setPathId] = useState<PathId | null>(null);
  const [minutes, setMinutes] = useState(30);
  const [date, setDate] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  const go = () =>
    start(async () => {
      if (!pathId) return;
      setError(null);
      if (!hasSession) {
        const res = await authClient.signIn.anonymous();
        if (res.error) {
          setError("Couldn't start a session. Is the server running with its database?");
          return;
        }
      }
      const r = await saveSetup({ pathId, dailyMinutes: minutes, targetDate: date || null });
      if (!r.ok) return setError(r.error);
      router.push(next);
      router.refresh();
    });

  return (
    <main className="mx-auto max-w-[1000px] px-5 md:px-8 py-12">
      {next === "/plan/job" && (
        <p className="mb-6 dashed px-4 py-3 text-[15.5px] max-w-[64ch]">
          Two quick questions first, then you paste the job ad. The answers size your plan.
        </p>
      )}
      {!hasSession && next !== "/plan/job" && (
        <div className="mb-10 sheet p-5 md:p-6 flex flex-col sm:flex-row sm:items-center gap-4">
          <div className="flex-1">
            <p className="display text-[23px] md:text-[26px]">Just want to look around first?</p>
            <p className="mt-1 text-[15.5px] text-ink-2">Open the full Python roadmap now. No check, no questions. You can fit it to you later.</p>
          </div>
          <OpenRoadmap signedIn={hasSession} className="btn btn-paper text-[16.5px] px-5 py-2.5 whitespace-nowrap">
            Open the full roadmap →
          </OpenRoadmap>
        </div>
      )}
      <p className="kicker">Step 1 of 2</p>
      <h1 className="display text-[38px] md:text-[48px] mt-3">
        What do you want to <em>actually</em> be able to do?
      </h1>
      <p className="mt-3 text-ink-2 max-w-[60ch]">
        Pick one goal. If it needs basics you don&apos;t have yet, they go on your map first, so nothing is assumed.
      </p>
      <div className="mt-8 grid sm:grid-cols-2 gap-4" role="radiogroup" aria-label="Goal">
        {paths.map((p) => (
          <button
            key={p.id}
            type="button"
            role="radio"
            aria-checked={pathId === p.id}
            onClick={() => setPathId(p.id)}
            className="choice !font-sans !block !p-5"
            data-selected={pathId === p.id}
          >
            <span className="display text-[22px] block">{p.title}</span>
            <span className="block mt-1.5 text-[15.5px] text-ink-2 whitespace-normal">{p.blurb}</span>
            <span className="block mt-3 font-mono text-[13px] text-ink-3">{p.skills} skills</span>
          </button>
        ))}
      </div>

      <div className={`mt-12 transition-opacity ${pathId ? "opacity-100" : "opacity-40 pointer-events-none"}`}>
        <p className="kicker">Step 2 of 2</p>
        <h2 className="display text-[30px] mt-2">How much time on a normal day?</h2>
        <p className="mt-2 text-ink-2">Be honest. A small plan you keep beats a big one you skip.</p>
        <div className="mt-5 flex flex-wrap gap-3" role="radiogroup" aria-label="Daily minutes">
          {MINUTES.map((m) => (
            <button
              key={m.v}
              type="button"
              role="radio"
              aria-checked={minutes === m.v}
              onClick={() => setMinutes(m.v)}
              className="choice !w-auto !font-sans !block !px-5"
              data-selected={minutes === m.v}
            >
              <span className="font-semibold block">{m.label}</span>
              <span className="text-[13.5px] text-ink-3">{m.note}</span>
            </button>
          ))}
        </div>
        <label className="mt-8 block max-w-[320px]">
          <span className="text-[15px] font-medium">Any date you&apos;re working toward? (optional)</span>
          <input type="date" className="field mt-2" value={date} onChange={(e) => setDate(e.target.value)} />
          <span className="text-[13.5px] text-ink-3 mt-1 block">Like the first interview of placement season.</span>
        </label>
        <div className="mt-10 flex flex-wrap items-center gap-4">
          <button type="button" className="btn text-[17px] px-6 py-3" disabled={!pathId || pending} onClick={go}>
            {pending ? "Setting up…" : NEXT_LABEL[next]}
          </button>
          {!hasSession && <span className="text-[14px] text-ink-3">You&apos;ll start as a guest. Save your progress with an email any time.</span>}
        </div>
        {error && <p className="mt-4 border-l-4 border-red pl-3 text-[15px]">{error}</p>}
      </div>
    </main>
  );
}
