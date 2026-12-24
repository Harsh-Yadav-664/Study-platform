import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { depthLabel, tierLabel } from "@/components/roadmap/labels";
import { contentLang } from "@/content/i18n/lang";
import { t as tt, tf, type DictKey } from "@/lib/i18n";
import { RoadmapSwitch } from "@/components/FeatureLinks";
import { requirePageUser } from "@/server/page-auth";
import { getMasteryMap } from "@/server/learner/store";
import { TrackSwitch } from "@/components/roadmap/TrackSwitch";
import { getStudyView, trackHindiShare, type TopicRow } from "@/server/roadmap";
import { GOALS } from "@/server/learner/studyPlan";
import { roadmapTrack, roadmapTrackTabs } from "@/server/tracks";
import { inLang } from "@/lib/i18n/server";

const STATE_NOTE: Record<TopicRow["state"], DictKey | null> = {
  new: null,
  reading: "rm.started",
  done: "rm.done",
  recall: "rm.recallDue",
};

async function RoadmapPageBody({ searchParams }: { searchParams: Promise<{ view?: string; track?: string }> }) {
  const user = await requirePageUser();
  const sp = await searchParams;
  const track = await roadmapTrack(user.id, sp.track);
  const [v, mastery] = await Promise.all([getStudyView(user.id, track), getMasteryMap(user.id)]);
  const lang = contentLang();
  const T = (k: DictKey) => tt(lang, k);
  const q = `track=${track}`;
  const placed = Object.keys(mastery).length > 0;
  const knownCount = v.stages.reduce((n, st) => n + st.topics.filter((t) => t.known).length, 0);
  // With no plan and nothing proven, "my path" would just be the full list with nothing marked,
  // so the full roadmap is the default until there's something to fit.
  const mine =
    sp.view === "mine" ? true : sp.view === "all" ? false : v.settings ? v.settings.source !== "everyone" : placed;
  const inGoal = new Set(GOALS[v.settings?.goal ?? "mastery"]);
  const pct = v.progress.inScope ? Math.round((v.progress.done / v.progress.inScope) * 100) : 0;

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{v.title} · {T("rm.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("rm.title")} <em>{T("rm.nothingSkipped")}</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        {tf(lang, "rm.totals", {
          topics: v.totals.topics,
          stages: v.totals.stages,
          cards: v.totals.cards,
          twists: v.totals.twists,
          checks: v.totals.checks,
          reviews: v.totals.reviews,
        })}
      </p>
      <PageIntro page="roadmap" className="mt-5" />
      <TrackSwitch base="/roadmap" tabs={roadmapTrackTabs()} current={track} />
      {track === "dsa" && <p className="mt-5 max-w-[70ch] text-[15px] text-ink-2">{T("rm.dsaLang")}</p>}
      {lang === "hi" && trackHindiShare(track) < 0.5 && (
        <p className="mt-5 max-w-[70ch] text-[15px] text-ink-2 border-l-2 border-red pl-3">{T("rm.notHindiYet")}</p>
      )}

      <div className="mt-7 max-w-[760px]">
        <RoadmapSwitch current={mine ? "mine" : "all"} track={track} placed={placed || Boolean(v.settings)} lang={lang} />
      </div>

      <div className="mt-4 grid grid-cols-2 lg:grid-cols-4 gap-3">
        <BigLink href={`/plan?${q}`} title={v.settings ? T("rm.changePlan") : T("rm.planDays")} body={T("rm.planDaysBody")} />
        <BigLink href="/plan/job" title={T("rm.fromJob")} body={T("rm.fromJobBody")} />
        <BigLink href="/questions" title={T("rm.interviewQs")} body={v.dueCards ? tf(lang, "rm.dueReview", { n: v.dueCards }) : T("rm.reworded")} />
        <BigLink href="/drills/ai-code" title={T("rm.reviewAi")} body={T("rm.reviewAiBody")} />
      </div>

      {v.settings && (
        <div className="mt-6 max-w-[520px]">
          <div className="meter">
            <i style={{ width: `${pct}%` }} />
          </div>
          <p className="mt-1.5 font-mono text-[13px] text-ink-3">
            {tf(lang, "rm.progress", { done: v.progress.done, scope: v.progress.inScope, day: v.settings.dayNumber, days: v.settings.days })}
          </p>
        </div>
      )}

      {mine && (
        <p className="mt-5 text-[15.5px] text-ink-2 max-w-[64ch]">
          {v.settings
            ? T("rm.sized")
            : knownCount > 0
              ? tf(lang, "rm.knownCount", { n: knownCount })
              : T("rm.nothingKnown")}
        </p>
      )}

      <nav className="mt-8 flex flex-wrap gap-2" aria-label={T("rm.jump")}>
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
                          {tierLabel(lang, t.tier).toLowerCase()}
                          {t.yield === 3 ? ` · ${T("rm.askedLot")}` : ""}
                        </span>
                      </span>
                      <span className="font-mono text-[13px] text-ink-3 text-right whitespace-nowrap">
                        {t.state !== "new"
                          ? `${STATE_NOTE[t.state] ? T(STATE_NOTE[t.state]!) : ""}${t.score ? ` ${t.score}` : ""}`
                          : mine && t.depth
                            ? depthLabel(lang, t.depth).toLowerCase()
                            : skip
                              ? T("rm.youKnow")
                              : outside
                                ? T("rm.beyond")
                                : tf(lang, "rm.minRange", { a: t.briefMin, b: t.deepMin })}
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

function BigLink({ href, title, body }: { href: string; title: string; body: string }) {
  return (
    <Link href={href} className="sheet-soft p-4 lift block">
      <span className="block font-semibold text-[17px]">{title} →</span>
      <span className="block mt-1 text-[14.5px] text-ink-3">{body}</span>
    </Link>
  );
}

export default async function RoadmapPage(props: Parameters<typeof RoadmapPageBody>[0]) {
  return inLang(() => RoadmapPageBody(props));
}
