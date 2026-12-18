import Link from "next/link";
import { t, tf } from "@/lib/i18n";
import type { MistakesData } from "@/server/profile/types";
import { shortDay, type PanelProps } from "./parts";

export function MistakesPanel({ data, lang }: PanelProps<MistakesData>) {
  if (data.entries.length === 0) {
    return (
      <div className="dashed p-4">
        <p className="text-[15.5px] text-ink-2">{t(lang, "profile.mistakes.empty")}</p>
      </div>
    );
  }
  return (
    <div>
      <ul className="divide-y divide-rule border-y border-rule">
        {data.entries.map((e) => (
          <li key={e.tag} className="py-2.5 flex items-baseline gap-3">
            <span className="font-mono text-[14px] text-red w-[36px] shrink-0">{e.count}×</span>
            <span className="flex-1 min-w-0">
              <span className="block font-semibold text-[15.5px]">{e.label}</span>
              <span className="block text-[13.5px] text-ink-3">
                {tf(lang, "profile.mistakes.lastSeen", { date: shortDay(lang, e.lastSeen.slice(0, 10)) })}
                {e.skill && <> · {e.skill.title}</>}
              </span>
            </span>
            <Link href={e.href} className="btn btn-sm btn-paper shrink-0">
              {t(lang, "profile.mistakes.fix")}
            </Link>
          </li>
        ))}
      </ul>
      <div className="mt-3 flex flex-wrap items-baseline justify-between gap-2">
        <span className="font-mono text-[13px] text-ink-3">{tf(lang, "profile.mistakes.total", { n: data.total })}</span>
        <Link href="/mistakes" className="link-quiet text-[14px]">
          {t(lang, "profile.mistakes.all")}
        </Link>
      </div>
    </div>
  );
}
