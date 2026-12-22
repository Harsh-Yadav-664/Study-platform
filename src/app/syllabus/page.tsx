import type { Metadata } from "next";
import Link from "next/link";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { TIER_LABEL } from "@/components/roadmap/labels";
import { roadmapTotals, roadmapTracks, stages } from "@/content/roadmap";
import { getTrack, isTrackId } from "@/content/tracks";
import { getServerSession } from "@/server/auth";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import { inLang } from "@/lib/i18n/server";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Syllabus: every topic on LogicForge",
  description: "The full Python and AI/ML syllabus: every stage and topic, from your first line of code to interview depth and internals.",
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

  return (
    <div className="min-h-screen">
      <SiteHeader signedIn={Boolean(session)} />
      <main className="mx-auto max-w-[1200px] px-5 md:px-8 py-12 md:py-16">
        <p className="kicker">Syllabus</p>
        <h1 className="display text-[40px] md:text-[56px] mt-3">
          {t.title}. <em>Every topic, in order.</em>
        </h1>
        <p className="mt-4 text-[18px] text-ink-2 max-w-[62ch]">
          {totals.topics} topics in {totals.stages} stages, {totals.cards} interview questions and {totals.checks} quick checks. Each topic
          has a brief view and an in-depth view, so the same list works for three days or three months.
        </p>
        <div className="mt-6 flex flex-wrap items-center gap-4">
          <OpenRoadmap signedIn={Boolean(session)} track={track} className="btn text-[17px] px-6 py-3">
            Open it and start learning →
          </OpenRoadmap>
          <span className="text-[15px] text-ink-3">No check needed. Every topic opens with its lesson and questions.</span>
        </div>
        <div className="tabs mt-8" role="tablist" aria-label="Subject">
          {tracks.map((id) => (
            <Link key={id} href={`/syllabus?track=${id}`} role="tab" aria-selected={id === track}>
              {getTrack(id).title}
            </Link>
          ))}
        </div>

        <div className="mt-10 grid lg:grid-cols-[240px_minmax(0,1fr)] gap-10">
          <nav className="hidden lg:block" aria-label="Stages">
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
                  <span className="ml-auto font-mono text-[13px] text-ink-3">{s.topics.length} topics</span>
                </div>
                <p className="mt-2 text-[16px] text-ink-3">{s.goal}</p>
                <ul className="mt-3">
                  {s.topics.map((tp) => (
                    <li key={tp.id} className="py-3 border-b border-dashed border-rule grid sm:grid-cols-[minmax(0,1fr)_auto] gap-x-6 gap-y-1">
                      <div>
                        <p className="text-[16.5px] font-medium">{tp.title}</p>
                        <p className="mt-0.5 text-[14.5px] text-ink-3 line-clamp-2">{tp.covers.slice(0, 5).join(" · ")}</p>
                      </div>
                      <p className="font-mono text-[13px] text-ink-3 sm:text-right whitespace-nowrap">
                        {TIER_LABEL[tp.tier]} · {tp.briefMin}–{tp.deepMin} min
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
            You don&apos;t have to read all of it. <em>The check shows which parts you can skip.</em>
          </p>
          <Link href={session ? "/today" : "/start"} className="btn text-[17px] px-6 py-3">
            {session ? "Open my day" : "Find my level, free"}
          </Link>
          <OpenRoadmap signedIn={Boolean(session)} track={track} className="btn btn-paper text-[17px] px-6 py-3 text-center">
            Open the roadmap, no check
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
