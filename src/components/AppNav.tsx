"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export function AppNav({ dueCount }: { dueCount: number }) {
  const path = usePathname();
  const items: { href: string; label: string; also?: string[] }[] = [
    { href: "/today", label: "Today" },
    { href: "/roadmap", label: "Roadmap", also: ["/tracks"] },
    {
      href: "/practice",
      label: dueCount > 0 ? `Practice · ${dueCount}` : "Practice",
      also: ["/review", "/questions", "/drills", "/interview", "/mistakes"],
    },
    { href: "/plan", label: "Plan" },
    { href: "/progress", label: "Progress", also: ["/map", "/proof", "/prove"] },
  ];
  return (
    <nav className="flex gap-6 overflow-x-auto text-[14px] -mb-px" aria-label="Main">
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
