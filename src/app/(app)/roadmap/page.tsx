import Link from "next/link";
import { DEPTH_LABEL, TIER_LABEL } from "@/components/roadmap/labels";
import { requirePageUser } from "@/server/page-auth";
import { TrackSwitch } from "@/components/roadmap/TrackSwitch";
import { getStudyView, type TopicRow } from "@/server/roadmap";
import { GOALS } from "@/server/learner/studyPlan";
import { roadmapTrack, roadmapTrackTabs } from "@/server/tracks";

const STATE_NOTE: Record<TopicRow["state"], string> = {
  new: "",
  reading: "started",
  done: "done",
  recall: "recall due",
};

export default async function RoadmapPage({ searchParams }: { searchParams: Promise<{ view?: string; track?: string }> }) {
  const user = await requirePageUser();
  const sp = await searchParams;
  const track = await roadmapTrack(user.id, sp.track);
  const v = await getStudyView(user.id, track);
  const q = `track=${track}`;
  const mine = sp.view !== "all" && v.settings?.source !== "everyone";
  const inGoal = new Set(GOALS[v.settings?.goal ?? "mastery"]);
  const pct = v.progress.inScope ? Math.round((v.progress.done / v.progress.inScope) * 100) : 0;

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{v.title} · zero to interview to mastery</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        The roadmap. <em>Nothing skipped.</em>
      </h1>
      <p className="mt-3 text-[15.5px] text-ink-2 max-w-[62ch]">
        {v.totals.topics} topics in {v.totals.stages} stages, {v.totals.cards} interview questions with{" "}
        {v.totals.twists} other wordings, and {v.totals.checks} quick checks, {v.totals.reviews} of them on code an AI wrote.
      </p>
      <TrackSwitch base="/roadmap" tabs={roadmapTrackTabs()} current={track} />

      <div className="mt-7 flex flex-wrap items-center gap-x-6 gap-y-3">
        <div className="tabs !border-b-0" role="tablist" aria-label="Which roadmap">
          <Link href={`/roadmap?${q}`} role="tab" aria-selected={mine} className={mine ? "border-b-[3px] border-red" : ""}>
            For me
          </Link>
          <Link href={`/roadmap?${q}&view=all`} role="tab" aria-selected={!mine} className={!mine ? "border-b-[3px] border-red" : ""}>
            Everything
          </Link>
        </div>
        <Link href={`/plan?${q}`} className="btn btn-sm">
          {v.settings ? `Plan: ${v.settings.days} days × ${v.settings.minutesPerDay} min` : "Plan my time"}
        </Link>
        <Link href="/questions" className="link-quiet text-[13.5px]">
          Interview questions{v.dueCards ? ` · ${v.dueCards} due` : ""}
        </Link>
        <Link href="/drills/ai-code" className="link-quiet text-[13.5px]">
          Review AI code
        </Link>
      </div>

      {v.settings && (
        <div className="mt-6 max-w-[520px]">
          <div className="meter">
            <i style={{ width: `${pct}%` }} />
          </div>
          <p className="mt-1.5 font-mono text-[12px] text-ink-3">
            {v.progress.done} of {v.progress.inScope} topics in your goal done · day {v.settings.dayNumber} of {v.settings.days}
          </p>
        </div>
      )}

      {mine && (
        <p className="mt-5 text-[13.5px] text-ink-3 max-w-[64ch]">
          {v.settings
            ? "Same topics as everyone, sized to you: what you've proven is a skim, the rest gets the depth your time allows."
            : "Take the 5-minute check or finish a few topics and this view marks what you can skim."}
        </p>
      )}

      {v.stages.map((st) => {
        const done = st.topics.filter((t) => t.state === "done" || t.state === "recall").length;
        return (
          <section key={st.key} className="mt-12">
            <div className="flex items-baseline gap-3 border-b-[1.5px] border-ink pb-2">
              <span className="font-display italic text-red text-[24px] leading-none">{st.no}</span>
              <h2 className="display text-[24px] flex-1">{st.title}</h2>
              <span className="font-mono text-[12px] text-ink-3">
                {done}/{st.topics.length}
              </span>
            </div>
            <p className="mt-2 text-[14px] text-ink-2">{st.goal}</p>
            <ol className="mt-2 stagger">
              {st.topics.map((t, i) => {
                const outside = mine && !inGoal.has(t.tier);
                const skip = mine && t.known && t.state !== "done";
                const sw = t.state !== "new" ? t.state : skip ? "skip" : "new";
                return (
                  <li key={t.id} style={{ ["--i" as string]: i } as React.CSSProperties} className={outside ? "opacity-55" : undefined}>
                    <Link
                      href={`/roadmap/${t.id}`}
                      className="grid grid-cols-[18px_1fr_auto] gap-3 items-center py-3 border-b border-dashed border-rule group"
                    >
                      <span className={`sw sw-${sw}`} aria-hidden />
                      <span className="min-w-0">
                        <span className="font-semibold text-[15.5px] group-hover:text-red transition-colors">{t.title}</span>
                        <span className="ml-2 font-mono text-[11.5px] text-ink-4">
                          {TIER_LABEL[t.tier].toLowerCase()}
                          {t.yield === 3 ? " · asked a lot" : ""}
                        </span>
                      </span>
                      <span className="font-mono text-[12px] text-ink-3 text-right whitespace-nowrap">
                        {t.state !== "new"
                          ? `${STATE_NOTE[t.state]}${t.score ? ` ${t.score}` : ""}`
                          : mine && t.depth
                            ? DEPTH_LABEL[t.depth].toLowerCase()
                            : skip
                              ? "you know this"
                              : outside
                                ? "beyond your goal"
                                : `${t.briefMin}–${t.deepMin} min`}
                      </span>
                    </Link>
                  </li>
                );
              })}
            </ol>
          </section>
        );
      })}
    </div>
  );
}
