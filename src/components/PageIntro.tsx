"use client";

import Link from "next/link";
import { useSyncExternalStore } from "react";
import type { DictKey } from "@/lib/i18n";
import { useT } from "@/lib/i18n/client";

/** Pages that carry an intro. Each needs "intro.<page>.title" and "intro.<page>.body" in the dictionaries. */
export type IntroPage =
  | "today"
  | "roadmap"
  | "practice"
  | "plan"
  | "planJob"
  | "progress"
  | "review"
  | "questions"
  | "aiCode"
  | "interview"
  | "mistakes"
  | "mistakeTag"
  | "map"
  | "proof"
  | "tracks"
  | "check"
  | "settings"
  | "prove"
  | "profile"
  | "search"
  | "quiz"
  | "daily"
  | "assess"
  | "certificate"
  | "visualise"
  | "glossary"
  | "readiness"
  | "cards";

const STORE_PREFIX = "lf-intro-hidden:";
const CHANGE_EVENT = "lf-intro-change";

function subscribe(onChange: () => void): () => void {
  window.addEventListener("storage", onChange);
  window.addEventListener(CHANGE_EVENT, onChange);
  return () => {
    window.removeEventListener("storage", onChange);
    window.removeEventListener(CHANGE_EVENT, onChange);
  };
}

function readHidden(page: IntroPage): boolean {
  try {
    return window.localStorage.getItem(STORE_PREFIX + page) === "1";
  } catch {
    return false;
  }
}

function writeHidden(page: IntroPage, hidden: boolean) {
  try {
    if (hidden) window.localStorage.setItem(STORE_PREFIX + page, "1");
    else window.localStorage.removeItem(STORE_PREFIX + page);
  } catch {
    // Private mode or storage off: the box just stays open.
  }
  window.dispatchEvent(new Event(CHANGE_EVENT));
}

/**
 * A short, friendly explainer under a page heading: what the page offers and what to do first,
 * with an optional "start here" link. Always shown on a first visit (the server render has it open);
 * once dismissed it shrinks to a small "What's on this page?" link, remembered per page in localStorage.
 */
export function PageIntro({
  page,
  start,
  className = "",
}: {
  page: IntroPage;
  start?: { href: string; label: DictKey };
  className?: string;
}) {
  const t = useT();
  const hidden = useSyncExternalStore(
    subscribe,
    () => readHidden(page),
    () => false
  );
  const title = t(`intro.${page}.title`);
  const body = t(`intro.${page}.body`);

  if (hidden) {
    return (
      <div className={className}>
        <button type="button" onClick={() => writeHidden(page, false)} className="link-quiet text-[14px]">
          {t("intro.show")}
        </button>
      </div>
    );
  }

  return (
    <aside className={`sheet-soft border-l-[3px] border-l-red px-4 py-3.5 md:px-5 max-w-[760px] enter ${className}`} aria-label={title}>
      <p className="kicker">{t("intro.kicker")}</p>
      <p className="mt-1 font-semibold text-[16.5px]">{title}</p>
      <p className="mt-1 text-[15.5px] text-ink-2 max-w-[68ch]">{body}</p>
      <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-2">
        {start && (
          <Link href={start.href} className="btn btn-sm">
            {t(start.label)} →
          </Link>
        )}
        <button type="button" onClick={() => writeHidden(page, true)} className="text-[14px] text-ink-3 hover:text-ink transition-colors">
          {t("intro.hide")}
        </button>
      </div>
    </aside>
  );
}
