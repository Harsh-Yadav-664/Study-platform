import Link from "next/link";
import { t, tf } from "@/lib/i18n";
import type { ReadinessData } from "@/server/profile/types";
import type { PanelProps } from "./parts";

export function ReadinessPanel({ data, lang }: PanelProps<ReadinessData>) {
  return (
    <div>
      <ul className="space-y-2">
        {data.roles.map((r) => (
          <li key={r.id}>
            <Link href={`/readiness?role=${r.id}`} className="flex items-center gap-3 text-[15px] hover:text-red">
              <span className="flex-1 min-w-0">{r.title}</span>
              <span className="w-24 h-2 bg-paper-2 border border-rule" aria-hidden>
                <span className="block h-full bg-red" style={{ width: `${Math.max(2, r.score)}%` }} />
              </span>
              <span className="font-mono text-[13px] w-8 text-right">{r.score}</span>
            </Link>
          </li>
        ))}
      </ul>
      {data.best?.boost && (
        <p className="mt-4 text-[14.5px] text-ink-2">
          {tf(lang, "profile.readiness.next", { role: data.best.title })}{" "}
          <Link href={data.best.boost.href} className="link-quiet">
            {data.best.boost.title} →
          </Link>
        </p>
      )}
      <Link href="/readiness" className="btn btn-sm btn-paper mt-4">
        {t(lang, "profile.readiness.open")} →
      </Link>
    </div>
  );
}
