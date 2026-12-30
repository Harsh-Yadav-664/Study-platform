"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { useT } from "@/lib/i18n/client";

type Item = { href: string; label: string; also?: string[]; wide?: boolean };

/**
 * The app's main menu. "bar" (wide screens): the five main places in a row and the rest under More,
 * so it never scrolls sideways. "scroll" (phones): every place in one swipeable row, no scrollbar.
 */
export function AppNav({ dueCount, variant = "bar" }: { dueCount: number; variant?: "bar" | "scroll" }) {
  const path = usePathname();
  const t = useT();
  const [more, setMore] = useState(false);
  const moreRef = useRef<HTMLDivElement>(null);
  const main: Item[] = [
    { href: "/today", label: t("nav.today"), also: ["/daily"] },
    { href: "/roadmap", label: t("nav.roadmap"), also: ["/tracks", "/search"] },
    { href: "/problems", label: t("nav.problems") },
    {
      href: "/practice",
      label: dueCount > 0 ? `${t("nav.practice")} · ${dueCount}` : t("nav.practice"),
      also: ["/review", "/questions", "/drills", "/interview", "/mistakes", "/visualise", "/glossary", "/cards"],
    },
    { href: "/assess", label: t("nav.tests"), also: ["/certificate"], wide: true },
  ];
  const rest: Item[] = [
    { href: "/quiz", label: t("nav.quiz") },
    { href: "/plan", label: t("nav.plan") },
    { href: "/progress", label: t("nav.progress"), also: ["/map", "/proof", "/prove", "/profile", "/readiness"] },
  ];
  const isOn = (it: Item) =>
    path === it.href || (it.href !== "/today" && path.startsWith(it.href)) || (it.also ?? []).some((p) => path.startsWith(p));

  useEffect(() => {
    if (!more) return;
    const close = (e: MouseEvent | KeyboardEvent) => {
      if (e instanceof KeyboardEvent ? e.key === "Escape" : !moreRef.current?.contains(e.target as Node)) setMore(false);
    };
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", close);
    return () => {
      document.removeEventListener("mousedown", close);
      document.removeEventListener("keydown", close);
    };
  }, [more]);

  const link = (it: Item, hideNarrow = false) => {
    const on = isOn(it);
    return (
      <Link
        key={it.href}
        href={it.href}
        className={`${hideNarrow && it.wide ? "max-xl:hidden " : ""}whitespace-nowrap py-[21px] border-b-2 ${on ? "border-red font-semibold" : "border-transparent text-ink-2 hover:text-ink"}`}
        aria-current={on ? "page" : undefined}
      >
        {it.label}
      </Link>
    );
  };

  if (variant === "scroll") {
    return (
      <nav className="no-scrollbar flex gap-6 overflow-x-auto text-[15px] -mb-px" aria-label={t("nav.main")}>
        {[...main, ...rest].map((it) => link(it))}
      </nav>
    );
  }

  const restOn = rest.some(isOn);
  return (
    <nav className="flex gap-5 xl:gap-6 text-[15px] -mb-px items-stretch" aria-label={t("nav.main")}>
      {main.map((it) => link(it, true))}
      <div className="relative flex" ref={moreRef}>
        <button
          type="button"
          className={`whitespace-nowrap py-[21px] border-b-2 ${restOn ? "border-red font-semibold" : "border-transparent text-ink-2 hover:text-ink"}`}
          aria-expanded={more}
          aria-haspopup="true"
          onClick={() => setMore((m) => !m)}
        >
          {t("nav.more")} ▾
        </button>
        {more && (
          <div className="absolute top-full left-0 mt-[1.5px] min-w-[180px] sheet py-1 z-30 shadow-[3px_3px_0_var(--color-shadow)]">
            {[...main.filter((it) => it.wide), ...rest].map((it) => (
              <Link
                key={it.href}
                href={it.href}
                onClick={() => setMore(false)}
                className={`${it.wide ? "xl:hidden " : ""}block px-4 py-2.5 text-[15px] hover:bg-paper-2 ${isOn(it) ? "font-semibold text-red" : ""}`}
                aria-current={isOn(it) ? "page" : undefined}
              >
                {it.label}
              </Link>
            ))}
          </div>
        )}
      </div>
    </nav>
  );
}
