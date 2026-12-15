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
  const knownCount = v.stages.reduce((n, st) => n + st.topics.filter((t) => t.known).length, 0);
  const pct = v.progress.inScope ? Math.round((v.progress.done / v.progress.inScope) * 100) : 0;

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{v.title} · zero to interview to mastery</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        The roadmap. <em>Nothing skipped.</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        {v.totals.topics} topics in {v.totals.stages} stages, {v.totals.cards} interview questions with{" "}
        {v.totals.twists} other wordings, and {v.totals.checks} quick checks, {v.totals.reviews} of them on code an AI wrote.
      </p>
      <TrackSwitch base="/roadmap" tabs={roadmapTrackTabs()} current={track} />

      <div className="mt-7 grid sm:grid-cols-3 gap-3" role="tablist" aria-label="Which roadmap">
        <ModeCard
          href={`/roadmap?${q}`}
          on={mine}
          title="Fitted to me"
          body={v.settings ? `Sized to your plan: ${v.settings.days} days × ${v.settings.minutesPerDay} min` : "Skims what you've proven, marks what's beyond your goal"}
        />
        <ModeCard href={`/roadmap?${q}&view=all`} on={!mine} title="Everything, in order" body="The full syllabus, the same for everyone" />
        <ModeCard href="/plan/job" on={false} title="From a job ad" body="Paste the requirements, see your gaps, plan for them" />
      </div>

      <div className="mt-5 flex flex-wrap items-center gap-x-6 gap-y-3">
        <Link href={`/plan?${q}`} className="btn btn-sm">
          {v.settings ? "Change my plan" : "Plan my time"}
        </Link>
        <Link href="/questions" className="link-quiet text-[15.5px]">
          Interview questions{v.dueCards ? ` · ${v.dueCards} due` : ""}
        </Link>
        <Link href="/drills/ai-code" className="link-quiet text-[15.5px]">
          Review AI code
        </Link>
        <Link href="/interview" className="link-quiet text-[15.5px]">
          Interview room
        </Link>
      </div>

      {v.settings && (
        <div className="mt-6 max-w-[520px]">
          <div className="meter">
            <i style={{ width: `${pct}%` }} />
          </div>
          <p className="mt-1.5 font-mono text-[13px] text-ink-3">
            {v.progress.done} of {v.progress.inScope} topics in your goal done · day {v.settings.dayNumber} of {v.settings.days}
          </p>
        </div>
      )}

      {mine && (
        <p className="mt-5 text-[15.5px] text-ink-2 max-w-[64ch]">
          {v.settings
            ? "Same topics as everyone, sized to you: what you've proven is a skim, the rest gets the depth your time allows."
            : knownCount > 0
              ? `${knownCount} topics are marked “you know this” from what you've proven. Plan your time to size the rest to your days.`
              : "Nothing is marked as known yet. Topics turn into a skim as you prove the skills behind them. Plan your time to size the rest to your days."}
        </p>
      )}

      <nav className="mt-8 flex flex-wrap gap-2" aria-label="Jump to a stage">
        {v.stages.map((st) => (
          <a key={st.key} href={`#stage-${st.key}`} className="border border-ink bg-paper-2 px-2.5 py-1 text-[14px] hover:bg-ink hover:text-paper transition-colors">
            <span className="font-display italic text-red mr-1">{st.no}</span>
            {st.title}
          </a>
        ))}
      </nav>

      {v.stages.map((st) => {
        const done = st.topics.filter((t) => t.state === "done" || t.state === "recall").length;
        return (
          <section key={st.key} id={`stage-${st.key}`} className="mt-12 scroll-mt-24">
            <div className="flex items-baseline gap-3 border-b-[1.5px] border-ink pb-2">
              <span className="font-display italic text-red text-[24px] leading-none">{st.no}</span>
              <h2 className="display text-[24px] flex-1">{st.title}</h2>
              <span className="font-mono text-[13px] text-ink-3">
                {done}/{st.topics.length}
              </span>
            </div>
            <p className="mt-2 text-[15px] text-ink-2">{st.goal}</p>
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
                        <span className="font-semibold text-[16.5px] group-hover:text-red transition-colors">{t.title}</span>
                        <span className="ml-2 font-mono text-[12.5px] text-ink-4">
                          {TIER_LABEL[t.tier].toLowerCase()}
                          {t.yield === 3 ? " · asked a lot" : ""}
                        </span>
                      </span>
                      <span className="font-mono text-[13px] text-ink-3 text-right whitespace-nowrap">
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

function ModeCard({ href, on, title, body }: { href: string; on: boolean; title: string; body: string }) {
  return (
    <Link
      href={href}
      role="tab"
      aria-selected={on}
      className={`block p-4 border-[1.5px] border-ink transition-colors ${on ? "bg-paper-2 shadow-[3px_3px_0_var(--color-red)]" : "bg-paper hover:bg-paper-2"}`}
    >
      <span className={`block text-[16.5px] ${on ? "font-semibold" : "font-medium"}`}>{title}</span>
      <span className="block mt-1 text-[14.5px] text-ink-3">{body}</span>
    </Link>
  );
}
