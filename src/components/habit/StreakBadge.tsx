import Link from "next/link";
import { Flame, Snowflake } from "lucide-react";
import { tf, t, type Lang } from "@/lib/i18n";

export interface StreakInfo {
  current: number;
  best: number;
  freezes: number;
  alive: boolean;
  doneToday: boolean;
}

/** The streak in one line: days in a row, freezes held, and whether today is done. */
export function StreakBadge({ s, lang, href = "/daily" }: { s: StreakInfo; lang: Lang; href?: string | null }) {
  const body = (
    <span className="inline-flex flex-wrap items-center gap-x-4 gap-y-1">
      <span className={`inline-flex items-center gap-1.5 font-semibold ${s.current > 0 ? "text-red" : "text-ink-2"}`}>
        <Flame size={18} strokeWidth={1.75} aria-hidden />
        {tf(lang, s.current === 1 ? "streak.dayOne" : "streak.days", { n: s.current })}
      </span>
      <span className="inline-flex items-center gap-1.5 text-ink-2 text-[14.5px]" title={t(lang, "streak.freezeTitle")}>
        <Snowflake size={16} strokeWidth={1.75} aria-hidden />
        {tf(lang, "streak.freezes", { n: s.freezes })}
      </span>
      <span className="text-[14.5px] text-ink-3">{tf(lang, "streak.best", { n: s.best })}</span>
    </span>
  );
  return href ? (
    <Link href={href} className="hi-plain">
      {body}
    </Link>
  ) : (
    body
  );
}
