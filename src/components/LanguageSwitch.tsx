"use client";

import { useRouter } from "next/navigation";
import { useTransition } from "react";
import { htmlLang, LANG_COOKIE, LANG_COOKIE_MAX_AGE, t, type Lang } from "@/lib/i18n";

/**
 * "EN / हिं" toggle. Saves the choice in the lf_lang cookie for a year and re-renders the page
 * on the server, so menus and page guides switch language. Lessons stay English (see lang.note).
 */
/** Saves the language for a year and sets <html lang>. Kept outside the component: it writes to the page. */
function persistLang(next: Lang) {
  document.cookie = `${LANG_COOKIE}=${next}; path=/; max-age=${LANG_COOKIE_MAX_AGE}; samesite=lax`;
  document.documentElement.lang = htmlLang(next);
}

export function LanguageSwitch({ lang, className = "" }: { lang: Lang; className?: string }) {
  const router = useRouter();
  const [pending, start] = useTransition();

  function choose(next: Lang) {
    if (next === lang || pending) return;
    persistLang(next);
    start(() => router.refresh());
  }

  const option = (value: Lang, label: string, title: string) => {
    const on = value === lang;
    return (
      <button
        type="button"
        onClick={() => choose(value)}
        aria-pressed={on}
        title={title}
        lang={value}
        className={`px-2 py-1 leading-none transition-colors ${on ? "bg-ink text-paper" : "text-ink-2 hover:text-ink"}`}
      >
        {label}
      </button>
    );
  };

  return (
    <div
      role="group"
      aria-label={t(lang, "lang.label")}
      title={t(lang, "lang.note")}
      className={`inline-flex items-stretch border-[1.5px] border-ink bg-paper-2 font-mono text-[12.5px] ${pending ? "opacity-60" : ""} ${className}`}
    >
      {option("en", "EN", t(lang, "lang.toEnglish"))}
      {option("hi", "हिं", t(lang, "lang.toHindi"))}
    </div>
  );
}
