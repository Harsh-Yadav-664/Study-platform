import Link from "next/link";
import { t, tf } from "@/lib/i18n";
import type { ActivityPanelData } from "@/server/profile/types";
import { EmptyState, shortDay, type PanelProps } from "./parts";

export function ActivityPanel({ data, lang }: PanelProps<ActivityPanelData>) {
  if (!data.everActive) return <EmptyState lang={lang} />;
  const max = Math.max(1, ...data.days.map((d) => d.count));
  const totals = [
    { key: "profile.activity.topics", n: data.totals.topics },
    { key: "profile.activity.checks", n: data.totals.checks },
    { key: "profile.activity.reviews", n: data.totals.reviews },
    { key: "profile.activity.practice", n: data.totals.practice },
  ] as const;
  const first = data.days[0]?.date;
  const last = data.days[data.days.length - 1]?.date;

  return (
    <div className="grid md:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] gap-6 md:gap-8">
      <div>
        <ul className="flex items-end gap-[3px] h-[84px] border-b-[1.5px] border-ink" aria-label={t(lang, "profile.activity.title")}>
          {data.days.map((d) => {
            const label = tf(lang, "profile.activity.day", { date: shortDay(lang, d.date, true), n: d.count });
            return (
              <li key={d.date} className="flex-1 h-full flex items-end" title={label}>
                <span className="sr-only">{label}</span>
                <span
                  aria-hidden
                  className={`block w-full ${d.count > 0 ? "bg-moss" : "bg-rule"}`}
                  style={{ height: d.count > 0 ? `${Math.max(10, (d.count / max) * 100)}%` : "3px" }}
                />
              </li>
            );
          })}
        </ul>
        {first && last && (
          <div className="mt-1.5 flex justify-between font-mono text-[12.5px] text-ink-3">
            <span>{shortDay(lang, first)}</span>
            <span>{shortDay(lang, last)}</span>
          </div>
        )}
        <dl className="mt-4 grid grid-cols-4 gap-2">
          {totals.map((x) => (
            <div key={x.key}>
              <dt className="kicker">{t(lang, x.key)}</dt>
              <dd className="display text-[24px] leading-none mt-1">{x.n}</dd>
            </div>
          ))}
        </dl>
      </div>

      <div>
        <p className="kicker">{t(lang, "profile.activity.latest")}</p>
        {data.recent.length === 0 ? (
          <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, "profile.activity.quiet")}</p>
        ) : (
          <ul className="mt-2 divide-y divide-rule">
            {data.recent.map((r) => (
              <li key={`${r.date}-${r.title}`} className="py-2 flex items-baseline gap-3">
                <span className="font-mono text-[12.5px] text-ink-3 w-[52px] shrink-0">{shortDay(lang, r.date)}</span>
                <span className="flex-1 min-w-0">
                  {r.href ? (
                    <Link href={r.href} className="font-semibold text-[15px] hover:text-red transition-colors">
                      {r.title}
                    </Link>
                  ) : (
                    <span className="font-semibold text-[15px]">{r.title}</span>
                  )}
                  <span className="block text-[13.5px] text-ink-3">{r.detail}</span>
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
