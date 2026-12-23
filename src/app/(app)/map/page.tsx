import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { statusLabel, Swatch } from "@/components/bits";
import { requireEnrolledUser } from "@/server/page-auth";
import { getMapView } from "@/server/views";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

function dueLabel(iso: string | null, p: ReturnType<typeof pageT>): string | null {
  if (!iso) return null;
  const days = Math.round((new Date(iso).getTime() - Date.now()) / 86_400_000);
  if (days <= 0) return p.T("map.due");
  if (days === 1) return p.T("map.tomorrow");
  return p.F("map.inDays", { n: days });
}

async function MapPageBody() {
  const { user } = await requireEnrolledUser("/map");
  const v = (await getMapView(user.id))!;
  const p = pageT();
  const { lang, T } = p;
  const offsets = v.groups.map((_, gi) => v.groups.slice(0, gi).reduce((sum, g) => sum + g.skills.length, 0));
  return (
    <div className="mx-auto max-w-[1200px] px-5 md:px-12 py-10">
      <p className="kicker">{T("pg.skillMap")} · {v.pathTitle}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("pg.title")} <em>{T("map.notWatched")}</em>
      </h1>
      <PageIntro page="map" className="mt-5" />
      <div className="mt-4 flex flex-wrap gap-5 text-[14.5px] text-ink-2">
        <span className="flex items-center gap-2">
          <Swatch status="known" lang={lang} /> {T("map.known")}
        </span>
        <span className="flex items-center gap-2">
          <Swatch status="shaky" lang={lang} /> {T("map.shaky")}
        </span>
        <span className="flex items-center gap-2">
          <Swatch status="not_learned" lang={lang} /> {T("map.toLearn")}
        </span>
      </div>

      {v.groups.map((g, gi) => (
        <section key={g.pathId} className="mt-12">
          <h2 className="display text-[26px] border-b-[1.5px] border-ink pb-2">{g.title}</h2>
          <ol className="mt-2">
            {g.skills.map((s, si) => {
              const n = offsets[gi] + si + 1;
              const due = dueLabel(s.reviewDue, p);
              return (
                <li key={s.id} className="grid grid-cols-[40px_1fr_auto] gap-4 items-center py-4 border-b border-dashed border-rule">
                  <span className="font-mono text-[13px] text-ink-3">{String(n).padStart(2, "0")}</span>
                  <div className="min-w-0">
                    <div className="flex items-center gap-2.5">
                      <Swatch status={s.status} lang={lang} />
                      <Link href={`/learn/${s.id}`} className="font-semibold text-[17px] hover:text-red">
                        {s.title}
                      </Link>
                    </div>
                    <p className="text-[15px] text-ink-2 mt-0.5 ml-[22px]">{s.outcome}</p>
                  </div>
                  <div className="text-right text-[14px] whitespace-nowrap">
                    <p className="font-mono text-ink-3">
                      {statusLabel(lang, s.status)}
                      {s.status !== "not_learned" ? ` · ${Math.round(s.pKnown * 100)}%` : ""}
                    </p>
                    {due && <p className="text-ink-3">{due}</p>}
                    {s.status === "shaky" && (
                      <Link href={`/prove/${s.id}`} className="text-red font-semibold">
                        {T("today.proveIt")} →
                      </Link>
                    )}
                  </div>
                </li>
              );
            })}
          </ol>
        </section>
      ))}
    </div>
  );
}

export default async function MapPage() {
  return inLang(() => MapPageBody());
}
