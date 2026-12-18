import Link from "next/link";
import type { ReactNode } from "react";
import { t, type Lang } from "@/lib/i18n";

/** Props every panel component gets. */
export interface PanelProps<T> {
  data: T;
  lang: Lang;
}

/** "2026-12-18" (a UTC day) as a short date in the learner's language. */
export function shortDay(lang: Lang, key: string, withWeekday = false): string {
  return new Date(`${key}T00:00:00.000Z`).toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", {
    day: "numeric",
    month: "short",
    ...(withWeekday ? { weekday: "short" } : {}),
    timeZone: "UTC",
  });
}

/** What a new learner sees in a panel with nothing in it yet, with a way to start. */
export function EmptyState({ lang, text, cta }: { lang: Lang; text?: string; cta?: { href: string; label: string } }) {
  const link = cta ?? { href: "/roadmap", label: t(lang, "profile.empty.cta") };
  return (
    <div className="dashed p-4">
      <p className="text-[15.5px] text-ink-2">{text ?? t(lang, "profile.empty.first")}</p>
      <Link href={link.href} className="btn btn-sm btn-paper mt-3">
        {link.label} →
      </Link>
    </div>
  );
}

/** A small label over a number. */
export function Stat({ label, value, note }: { label: string; value: ReactNode; note?: ReactNode }) {
  return (
    <div>
      <p className="kicker">{label}</p>
      <p className="display text-[34px] leading-none mt-1.5">{value}</p>
      {note && <p className="mt-1.5 font-mono text-[13px] text-ink-3">{note}</p>}
    </div>
  );
}

/** A thin progress bar. */
export function Bar({ value, total, label, tone = "moss" }: { value: number; total: number; label: string; tone?: "moss" | "red" | "mustard" }) {
  const pct = total > 0 ? Math.min(100, (value / total) * 100) : 0;
  const fill = tone === "red" ? "var(--color-red)" : tone === "mustard" ? "var(--color-mustard)" : undefined;
  return (
    <div className="meter" role="img" aria-label={label}>
      <i style={{ width: `${pct}%`, ...(fill ? { background: fill } : {}) }} />
    </div>
  );
}

export function percent(right: number, total: number): string {
  return total > 0 ? `${Math.round((right / total) * 100)}%` : "–";
}
