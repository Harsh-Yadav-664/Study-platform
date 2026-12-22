import Link from "next/link";
import { getTopic } from "@/content/roadmap";
import { allTracks } from "@/content/tracks";
import { PageIntro } from "@/components/PageIntro";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";
import { searchTopics, type SearchHit, type TextPart } from "@/server/search";

/** Shown when a search is empty or finds nothing: the topics people look for most, across both tracks. */
const POPULAR = [
  "ds-dicts",
  "ds-comprehensions",
  "fn-decorators",
  "it-generators",
  "oop-classes",
  "fn-recursion",
  "ai-start-ai-vs-ml",
  "ai-eval-bias-variance",
  "ai-pd-groupby",
  "ai-nlp-transformer",
];

function Marked({ parts }: { parts: TextPart[] }) {
  return parts.map((p, i) =>
    p.hit ? (
      <mark key={i} className="bg-mustard-soft text-ink px-[1px]">
        {p.text}
      </mark>
    ) : (
      <span key={i}>{p.text}</span>
    )
  );
}

function one(v: string | string[] | undefined): string {
  return (Array.isArray(v) ? v[0] : v) ?? "";
}

async function SearchPageBody({ searchParams }: { searchParams: Promise<{ q?: string | string[] }> }) {
  await requirePageUser();
  const lang = await getLang();
  const q = one((await searchParams).q).trim().slice(0, 80);
  const hits = q ? searchTopics(q, { limit: 40 }) : [];
  const groups = allTracks().map((tr) => ({ track: tr, hits: hits.filter((h) => h.trackId === tr.id) })).filter((g) => g.hits.length > 0);
  const popular = POPULAR.map((id) => getTopic(id)).filter((x) => x !== undefined);

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "search.page.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "search.page.heading")} <em>{t(lang, "search.page.headingEm")}</em>
      </h1>
      <PageIntro page="search" className="mt-5" />

      <form action="/search" method="get" role="search" className="mt-7 flex gap-3 max-w-[640px]">
        <label className="flex-1 min-w-0">
          <span className="sr-only">{t(lang, "search.label")}</span>
          <input
            type="search"
            name="q"
            defaultValue={q}
            maxLength={80}
            placeholder={t(lang, "search.page.placeholder")}
            autoComplete="off"
            enterKeyHint="search"
            className="field"
          />
        </label>
        <button type="submit" className="btn">
          {t(lang, "search.page.button")}
        </button>
      </form>

      {q && hits.length > 0 && (
        <p className="mt-6 text-[15px] text-ink-3" role="status">
          {hits.length === 1 ? tf(lang, "search.page.countOne", { q }) : tf(lang, "search.page.count", { n: hits.length, q })}
        </p>
      )}

      {groups.map((g) => (
        <section key={g.track.id} className="mt-8" aria-labelledby={`track-${g.track.id}`}>
          <h2 id={`track-${g.track.id}`} className="display text-[26px] flex items-baseline gap-3">
            {g.track.title} <span className="font-mono text-[13px] text-ink-3 tracking-wide">{g.hits.length}</span>
          </h2>
          <ul className="mt-3 grid gap-3 stagger">
            {g.hits.map((h, i) => (
              <li key={h.href} style={{ "--i": i } as React.CSSProperties}>
                <ResultCard hit={h} lessonLabel={t(lang, "search.lesson")} />
              </li>
            ))}
          </ul>
        </section>
      ))}

      {hits.length === 0 && (
        <section className="mt-8 max-w-[760px]">
          {q ? (
            <>
              <p className="text-[17px] font-semibold">{tf(lang, "search.page.none", { q })}</p>
              <p className="mt-1 text-[15.5px] text-ink-2">{t(lang, "search.page.noneHint")}</p>
            </>
          ) : (
            <p className="text-[16px] text-ink-2">{t(lang, "search.page.empty")}</p>
          )}
          <p className="kicker mt-6">{t(lang, "search.page.popular")}</p>
          <ul className="mt-3 flex flex-wrap gap-2.5">
            {popular.map((tp) => (
              <li key={tp.id}>
                <Link href={`/roadmap/${tp.id}`} className="sheet-soft lift inline-block px-3 py-1.5 text-[15px]">
                  {tp.title}
                </Link>
              </li>
            ))}
          </ul>
          <p className="mt-6">
            <Link href="/roadmap" className="link-quiet text-[15px]">
              {t(lang, "search.page.browse")} →
            </Link>
          </p>
        </section>
      )}
    </div>
  );
}

function ResultCard({ hit, lessonLabel }: { hit: SearchHit; lessonLabel: string }) {
  return (
    <Link href={hit.href} className="sheet p-4 md:p-5 block lift">
      <span className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <span className="font-semibold text-[17px] leading-snug">
          <Marked parts={hit.titleParts} />
        </span>
        <span className="font-mono text-[12px] tracking-wide uppercase text-ink-3">{hit.kind === "lesson" ? lessonLabel : hit.stageTitle}</span>
      </span>
      <span className="mt-1.5 block text-[15px] text-ink-2">
        <Marked parts={hit.snippetParts} />
      </span>
    </Link>
  );
}

export default async function SearchPage(props: Parameters<typeof SearchPageBody>[0]) {
  return inLang(() => SearchPageBody(props));
}
