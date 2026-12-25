import type { Metadata } from "next";
import Link from "next/link";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { tierLabel } from "@/components/roadmap/labels";
import { pageT } from "@/lib/i18n/page";
import { roadmapTotals, roadmapTracks, stages } from "@/content/roadmap";
import { getTrack, isTrackId } from "@/content/tracks";
import { getServerSession } from "@/server/auth";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import { inLang } from "@/lib/i18n/server";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Syllabus: every topic on LogicForge",
  description: "The full LogicForge syllabus: Python, AI/ML, DSA, C++, Java and competitive programming, every stage and topic from your first line of code to interview depth.",
};

/** Public outline of every roadmap. Titles and timings only: no answers or checks. */
async function SyllabusBody({ searchParams }: { searchParams: Promise<{ track?: string }> }) {
  const { track: raw } = await searchParams;
  const tracks = roadmapTracks();
  const track = isTrackId(raw) && tracks.includes(raw) ? raw : "python";
  const session = await getServerSession();
  const t = getTrack(track);
  const totals = roadmapTotals(track);
  const list = stages(track);
  const { lang, T, F } = pageT();

  return (
    <div className="min-h-screen">
      <SiteHeader signedIn={Boolean(session)} />
      <main className="mx-auto max-w-[1200px] px-5 md:px-8 py-12 md:py-16">
        <p className="kicker">{T("site.syllabus")}</p>
        <h1 className="display text-[40px] md:text-[56px] mt-3">
          {t.title}. <em>{T("sy.everyTopic")}</em>
        </h1>
        <p className="mt-4 text-[18px] text-ink-2 max-w-[62ch]">
          {F("sy.intro", { topics: totals.topics, stages: totals.stages, cards: totals.cards, checks: totals.checks })}
        </p>
        <div className="mt-6 flex flex-wrap items-center gap-4">
          <OpenRoadmap signedIn={Boolean(session)} track={track} className="btn text-[17px] px-6 py-3">
            {T("sy.open")} →
          </OpenRoadmap>
          <span className="text-[15px] text-ink-3">{T("sy.noCheck")}</span>
        </div>
        <div className="tabs mt-8" role="tablist" aria-label={T("sy.subject")}>
          {tracks.map((id) => (
            <Link key={id} href={`/syllabus?track=${id}`} role="tab" aria-selected={id === track}>
              {getTrack(id).title}
            </Link>
          ))}
        </div>

        <div className="mt-10 grid lg:grid-cols-[240px_minmax(0,1fr)] gap-10">
          <nav className="hidden lg:block" aria-label={T("sy.stages")}>
            <ol className="sticky top-24 space-y-1 text-[15px]">
              {list.map((s) => (
                <li key={s.id}>
                  <a href={`#${s.id}`} className="flex gap-2 py-1 text-ink-2 hover:text-red">
                    <span className="font-display italic text-red w-5">{s.no}</span>
                    {s.title}
                  </a>
                </li>
              ))}
            </ol>
          </nav>
          <div className="space-y-12">
            {list.map((s) => (
              <section key={s.id} id={s.id} className="scroll-mt-24">
                <div className="flex items-baseline gap-3 border-b-[1.5px] border-ink pb-2">
                  <span className="font-display italic text-red text-[28px]">{s.no}</span>
                  <h2 className="display text-[28px]">{s.title}</h2>
                  <span className="ml-auto font-mono text-[13px] text-ink-3">{F("sy.nTopics", { n: s.topics.length })}</span>
                </div>
                <p className="mt-2 text-[16px] text-ink-3">{s.goal}</p>
                <ul className="mt-3">
                  {s.topics.map((tp) => (
                    <li key={tp.id} className="py-3 border-b border-dashed border-rule grid sm:grid-cols-[minmax(0,1fr)_auto] gap-x-6 gap-y-1">
                      <div>
                        <Link href={`/topics/${tp.id}`} className="text-[16.5px] font-medium hover:text-red">{tp.title}</Link>
                        <p className="mt-0.5 text-[14.5px] text-ink-3 line-clamp-2">{tp.covers.slice(0, 5).join(" · ")}</p>
                      </div>
                      <p className="font-mono text-[13px] text-ink-3 sm:text-right whitespace-nowrap">
                        {tierLabel(lang, tp.tier)} · {F("rm.minRange", { a: tp.briefMin, b: tp.deepMin })}
                      </p>
                    </li>
                  ))}
                </ul>
              </section>
            ))}
          </div>
        </div>

        <div className="mt-16 sheet p-7 md:p-9 flex flex-col md:flex-row md:items-center gap-6">
          <p className="display text-[26px] md:text-[30px] flex-1">
            {T("sy.dontRead")} <em>{T("sy.checkShows")}</em>
          </p>
          <Link href={session ? "/today" : "/start"} className="btn text-[17px] px-6 py-3">
            {session ? T("sy.openDay") : T("sy.findFree")}
          </Link>
          <OpenRoadmap signedIn={Boolean(session)} track={track} className="btn btn-paper text-[17px] px-6 py-3 text-center">
            {T("sy.openNoCheck")}
          </OpenRoadmap>
        </div>
      </main>
      <SiteFooter />
    </div>
  );
}

export default async function Syllabus(props: Parameters<typeof SyllabusBody>[0]) {
  return inLang(() => SyllabusBody(props));
}
