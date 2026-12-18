import Link from "next/link";
import { t, type DictKey } from "@/lib/i18n";
import type { ReviseData, RevisionItem } from "@/server/profile/types";
import { EmptyState, type PanelProps } from "./parts";

const REASON_KEY = {
  due: "profile.revise.reason.due",
  low: "profile.revise.reason.low",
  old: "profile.revise.reason.old",
} as const satisfies Record<RevisionItem["reason"], DictKey>;

const REASON_TONE: Record<RevisionItem["reason"], string> = {
  due: "text-red",
  low: "text-mustard",
  old: "text-ink-3",
};

export function RevisePanel({ data, lang }: PanelProps<ReviseData>) {
  const nothingDue = data.dueSkills.count === 0 && data.dueCards === 0 && data.topics.length === 0;
  if (nothingDue && data.finishedTopics === 0) return <EmptyState lang={lang} text={t(lang, "profile.revise.empty")} />;
  return (
    <div className="space-y-4">
      {(data.dueSkills.count > 0 || data.dueCards > 0) && (
        <div className="grid grid-cols-2 gap-3">
          {data.dueSkills.count > 0 && (
            <Link href="/review" className="sheet-soft lift p-3.5 block">
              <span className="kicker">{t(lang, "profile.revise.skillsDue")}</span>
              <span className="block display text-[28px] leading-none mt-1">{data.dueSkills.count}</span>
              <span className="block mt-1 text-[13.5px] text-ink-3 truncate">{data.dueSkills.titles.join(" · ")}</span>
            </Link>
          )}
          {data.dueCards > 0 && (
            <Link href="/questions" className="sheet-soft lift p-3.5 block">
              <span className="kicker">{t(lang, "profile.revise.cardsDue")}</span>
              <span className="block display text-[28px] leading-none mt-1">{data.dueCards}</span>
            </Link>
          )}
        </div>
      )}
      {data.topics.length > 0 ? (
        <ul className="divide-y divide-rule border-y border-rule">
          {data.topics.map((r) => (
            <li key={r.topicId}>
              <Link href={r.href} className="flex items-baseline gap-3 py-2.5 group">
                <span className={`font-mono text-[12px] uppercase tracking-wide w-[92px] shrink-0 ${REASON_TONE[r.reason]}`}>
                  {t(lang, REASON_KEY[r.reason])}
                </span>
                <span className="flex-1 min-w-0">
                  <span className="block font-semibold text-[15.5px] group-hover:text-red transition-colors">{r.title}</span>
                  <span className="block text-[14px] text-ink-3">{r.detail}</span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        nothingDue && <p className="text-[15.5px] text-ink-2">{t(lang, "profile.revise.allClear")}</p>
      )}
    </div>
  );
}
