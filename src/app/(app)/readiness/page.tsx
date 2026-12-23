import Link from "next/link";
import { PageIntro } from "@/components/PageIntro";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";
import { getReadiness } from "@/server/readiness";

function Bar({ value }: { value: number }) {
  const tone = value >= 75 ? "bg-moss" : value >= 45 ? "bg-mustard" : "bg-red";
  return (
    <div className="h-2.5 bg-paper-2 border border-rule" aria-hidden>
      <div className={`h-full ${tone}`} style={{ width: `${Math.max(2, value)}%` }} />
    </div>
  );
}

async function ReadinessBody({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const user = await requirePageUser();
  const lang = await getLang();
  const sp = await searchParams;
  const all = await getReadiness(user.id, t(lang, "ready.exercises"));
  const asked = typeof sp.role === "string" ? sp.role : undefined;
  const r = all.find((x) => x.role.id === asked) ?? [...all].sort((a, b) => b.score - a.score)[0];
  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "ready.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "ready.heading")} <em>{t(lang, "ready.headingEm")}</em>
      </h1>
      <PageIntro page="readiness" className="mt-5" />

      <div className="mt-7 flex flex-wrap gap-2" role="group" aria-label={t(lang, "ready.role")}>
        {all.map((x) => (
          <Link
            key={x.role.id}
            href={`/readiness?role=${x.role.id}`}
            aria-current={x.role.id === r.role.id ? "true" : undefined}
            className={`px-3 py-2 border-[1.5px] text-[14.5px] ${x.role.id === r.role.id ? "border-red text-red font-semibold" : "border-rule"}`}
          >
            {x.role.title} <span className="font-mono text-[13px] text-ink-3">{x.score}</span>
          </Link>
        ))}
      </div>

      <section className="mt-6 sheet p-6 md:p-8 grid md:grid-cols-[220px_1fr] gap-6">
        <div>
          <p className="kicker">{r.role.title}</p>
          <p className="display text-[64px] leading-none mt-2">
            {r.score}
            <span className="text-[24px] text-ink-3">/100</span>
          </p>
          <p className="mt-2 text-[14px] text-ink-3">{t(lang, "ready.guide")}</p>
        </div>
        <div>
          <h2 className="kicker">{t(lang, "ready.raise")}</h2>
          {r.boosts.length === 0 ? (
            <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, "ready.full")}</p>
          ) : (
            <ol className="mt-3 space-y-2.5">
              {r.boosts.map((b, i) => (
                <li key={b.href}>
                  <Link href={b.href} className="sheet-soft lift p-3.5 flex items-start gap-3">
                    <span className="font-display italic text-red text-[24px] leading-none">{i + 1}</span>
                    <span className="flex-1 min-w-0">
                      <span className="block font-semibold">{b.title}</span>
                      <span className="block text-[14px] text-ink-3">{b.area}</span>
                    </span>
                    <span className="font-mono text-[13.5px] text-moss whitespace-nowrap">{tf(lang, "ready.points", { n: b.points })}</span>
                  </Link>
                </li>
              ))}
            </ol>
          )}
        </div>
      </section>

      <h2 className="kicker mt-8">{t(lang, "ready.byArea")}</h2>
      <ul className="mt-3 grid sm:grid-cols-2 gap-x-8 gap-y-3">
        {r.areas.map((a) => (
          <li key={a.title}>
            <div className="flex justify-between text-[15px]">
              <span>{a.title}</span>
              <span className="font-mono text-[13.5px] text-ink-3">{a.score}</span>
            </div>
            <Bar value={a.score} />
          </li>
        ))}
      </ul>
    </div>
  );
}

export default async function ReadinessPage(props: Parameters<typeof ReadinessBody>[0]) {
  return inLang(() => ReadinessBody(props));
}
