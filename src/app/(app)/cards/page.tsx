import Link from "next/link";
import { z } from "zod";
import { allTopics, getTopic, hasRoadmap, roadmapTracks } from "@/content/roadmap";
import { getTrack, TRACK_IDS } from "@/content/tracks";
import { Markdown } from "@/components/Markdown";
import { PageIntro } from "@/components/PageIntro";
import { PrintButton } from "@/components/PrintButton";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";

const querySchema = z.object({
  topic: z.string().regex(/^[a-z0-9-]+$/).max(80).optional(),
  track: z.enum(TRACK_IDS).optional(),
});

/** A topic's or a subject's interview cards and memory hooks: download for a flashcard app, or print. */
async function CardsBody({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  await requirePageUser();
  const lang = await getLang();
  const sp = await searchParams;
  const parsed = querySchema.safeParse({ topic: typeof sp.topic === "string" ? sp.topic : undefined, track: typeof sp.track === "string" ? sp.track : undefined });
  const q = parsed.success ? parsed.data : {};
  const topic = q.topic ? getTopic(q.topic) : undefined;
  const track = !topic && q.track && hasRoadmap(q.track) ? q.track : undefined;
  const topics = topic ? [topic] : track ? allTopics(track) : [];
  const scope = topic ? `topic=${topic.id}` : track ? `track=${track}` : "";
  const cardCount = topics.reduce((n, x) => n + x.interview.length + (x.hook ? 1 : 0), 0);

  return (
    <div className="mx-auto max-w-[980px] px-5 md:px-12 py-10 print-sheet">
      <div className="no-print">
        <p className="kicker">{t(lang, "cards.kicker")}</p>
        <h1 className="display text-[38px] md:text-[46px] mt-2">
          {t(lang, "cards.heading")} <em>{t(lang, "cards.headingEm")}</em>
        </h1>
        <PageIntro page="cards" className="mt-5" />
        <div className="mt-6 flex flex-wrap items-center gap-2">
          <span className="kicker mr-2">{t(lang, "cards.wholeSubject")}</span>
          {roadmapTracks().map((id) => (
            <Link key={id} href={`/cards?track=${id}`} className={`px-3 py-1.5 border-[1.5px] text-[14.5px] ${id === track ? "border-red text-red font-semibold" : "border-rule"}`}>
              {getTrack(id).title}
            </Link>
          ))}
        </div>
      </div>

      {topics.length === 0 ? (
        <p className="mt-6 dashed p-5 text-[15.5px] text-ink-2 no-print">{t(lang, "cards.pick")}</p>
      ) : (
        <>
          <div className="mt-6 sheet p-5 flex flex-wrap items-center gap-3 no-print">
            <p className="flex-1 min-w-[220px] text-[15.5px]">
              <b>{topic ? topic.title : getTrack(track!).title}</b> · {tf(lang, "cards.count", { n: cardCount })}
            </p>
            <a href={`/api/export/cards?${scope}&format=tsv`} className="btn btn-sm">
              {t(lang, "cards.anki")}
            </a>
            <a href={`/api/export/cards?${scope}&format=csv`} className="btn btn-sm btn-paper">
              {t(lang, "cards.csv")}
            </a>
            <PrintButton />
          </div>
          <p className="mt-2 text-[14px] text-ink-3 no-print">{t(lang, "cards.ankiHow")}</p>

          <h2 className="display text-[28px] mt-8 print-only">{topic ? topic.title : getTrack(track!).title}</h2>
          <ol className="mt-4 space-y-3">
            {topics.flatMap((x) => [
              ...x.interview.map((c, i) => (
                <li key={`${x.id}-${i}`} className="sheet-soft p-4 break-inside-avoid">
                  {!topic && <p className="kicker">{x.title}</p>}
                  <Markdown text={c.q} className="font-semibold mt-1" />
                  <Markdown text={c.a} className="mt-2 text-[15px]" />
                  {c.twists.length > 0 && (
                    <div className="mt-2 text-[14px] text-ink-2">
                      <b>{t(lang, "cards.alsoAsked")}</b>
                      <ul className="list-disc pl-5">
                        {c.twists.map((w, j) => (
                          <li key={j}>
                            <Markdown text={w} />
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </li>
              )),
              ...(x.hook
                ? [
                    <li key={`${x.id}-hook`} className="sheet-soft p-4 break-inside-avoid">
                      <p className="kicker">
                        {t(lang, "cards.hook")}: {x.title}
                      </p>
                      <Markdown text={x.hook.picture} className="mt-1 text-[15px]" />
                      <Markdown text={x.hook.remember} className="mt-1 font-semibold text-[15px]" />
                    </li>,
                  ]
                : []),
            ])}
          </ol>
        </>
      )}
    </div>
  );
}

export default async function CardsPage(props: Parameters<typeof CardsBody>[0]) {
  return inLang(() => CardsBody(props));
}
