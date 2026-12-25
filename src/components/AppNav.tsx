"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useT } from "@/lib/i18n/client";

export function AppNav({ dueCount }: { dueCount: number }) {
  const path = usePathname();
  const t = useT();
  const items: { href: string; label: string; also?: string[] }[] = [
    { href: "/today", label: t("nav.today"), also: ["/daily"] },
    { href: "/roadmap", label: t("nav.roadmap"), also: ["/tracks", "/search"] },
    {
      href: "/practice",
      label: dueCount > 0 ? `${t("nav.practice")} · ${dueCount}` : t("nav.practice"),
      also: ["/review", "/questions", "/drills", "/interview", "/mistakes", "/visualise", "/glossary", "/cards"],
    },
    { href: "/problems", label: t("nav.problems") },
    { href: "/assess", label: t("nav.tests"), also: ["/certificate"] },
    { href: "/quiz", label: t("nav.quiz") },
    { href: "/plan", label: t("nav.plan") },
    { href: "/progress", label: t("nav.progress"), also: ["/map", "/proof", "/prove", "/profile", "/readiness"] },
  ];
  return (
    <nav className="flex gap-6 overflow-x-auto text-[15px] -mb-px" aria-label={t("nav.main")}>
      {items.map((it) => {
        const on =
          path === it.href ||
          (it.href !== "/today" && path.startsWith(it.href)) ||
          (it.also ?? []).some((p) => path.startsWith(p));
        return (
          <Link
            key={it.href}
            href={it.href}
            className={`whitespace-nowrap py-[21px] border-b-2 ${on ? "border-red font-semibold" : "border-transparent text-ink-2 hover:text-ink"}`}
            aria-current={on ? "page" : undefined}
          >
            {it.label}
          </Link>
        );
      })}
    </nav>
  );
}
