import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { AppHeader } from "@/components/AppHeader";
import { Markdown } from "@/components/Markdown";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import { DIFF_CLASS, DIFF_LABEL } from "@/components/problems/labels";
import { allTopics, getTopic, trackLang } from "@/content/roadmap";
import { getTrack } from "@/content/tracks";
import { inLang } from "@/lib/i18n/server";
import { getServerSession } from "@/server/auth";
import { problemsForTopic } from "@/server/problems";

export const dynamic = "force-dynamic";

type Params = { params: Promise<{ id: string }> };

/** Public, findable summary of one roadmap topic: what it covers and the short notes. The full lesson opens in the app. */
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const t = getTopic((await params).id);
  if (!t) return {};
  const track = getTrack(t.track).title;
  return {
    title: `${t.title} (${track})`,
    description: `${t.title}: ${t.covers.slice(0, 4).join(", ")}. Short notes, worked examples, interview questions and quick checks on LogicForge.`.slice(0, 300),
    alternates: { canonical: `/topics/${t.id}` },
  };
}

async function TopicBody({ params }: Params) {
  const { id } = await params;
  const t = getTopic(id);
  if (!t) notFound();
  const session = await getServerSession();
  const track = getTrack(t.track);
  const siblings = allTopics(t.track);
  const at = siblings.findIndex((x) => x.id === t.id);
  const prev = siblings[at - 1];
  const next = siblings[at + 1];
  const problems = problemsForTopic(t.id);

  return (
    <div className="min-h-screen">
      {session ? <AppHeader user={session.user} /> : <SiteHeader signedIn={false} />}
      <main className="mx-auto max-w-[900px] px-5 md:px-8 py-10 md:py-14">
        <nav className="text-[14px] text-ink-3 flex flex-wrap gap-2">
          <Link href={`/syllabus?track=${t.track}`} className="link-quiet">
            {track.title} syllabus
          </Link>
          <span>·</span>
          <span>
            Stage {t.stage}: {t.stageTitle}
          </span>
        </nav>
        <h1 className="display text-[36px] md:text-[48px] mt-3">{t.title}</h1>
        <ul className="mt-4 flex flex-wrap gap-2">
          {t.covers.map((c) => (
            <li key={c} className="px-2.5 py-1 border border-rule text-[14px] text-ink-2">
              {c}
            </li>
          ))}
        </ul>
        <div className="mt-6 flex flex-wrap items-center gap-4">
          <OpenRoadmap signedIn={Boolean(session)} track={t.track} to={`/roadmap/${t.id}`} className="btn text-[16.5px] px-5 py-2.5">
            Open the full lesson →
          </OpenRoadmap>
          <span className="text-[14.5px] text-ink-3">Deep dive, interview questions and quick checks. No account needed.</span>
        </div>
        <section className="mt-10">
          <h2 className="kicker">Short notes</h2>
          <Markdown text={t.brief} className="prose-lf mt-3 text-[17px]" defaultLang={trackLang(t.track)} />
        </section>
        {problems.length > 0 && (
          <section className="mt-10">
            <h2 className="kicker">Practise it</h2>
            <ul className="mt-3 sheet divide-y divide-dashed divide-rule">
              {problems.map((p) => (
                <li key={p.id}>
                  <Link href={`/problems/${p.id}`} className="flex gap-3 items-baseline px-4 py-3 hover:bg-paper-2">
                    <span className="flex-1 font-medium">{p.title}</span>
                    <span className={`font-mono text-[13.5px] ${DIFF_CLASS[p.difficulty]}`}>{DIFF_LABEL[p.difficulty]}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        )}
        <nav className="mt-12 flex justify-between gap-4 text-[15px] border-t-[1.5px] border-ink pt-4">
          {prev ? (
            <Link href={`/topics/${prev.id}`} className="link-quiet">
              ← {prev.title}
            </Link>
          ) : (
            <span />
          )}
          {next && (
            <Link href={`/topics/${next.id}`} className="link-quiet text-right">
              {next.title} →
            </Link>
          )}
        </nav>
      </main>
      <SiteFooter />
    </div>
  );
}

export default async function TopicPage(props: Params) {
  return inLang(() => TopicBody(props));
}
