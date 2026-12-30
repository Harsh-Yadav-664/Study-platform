"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useId, useRef, useState } from "react";
import { Search, X } from "lucide-react";
import { useT } from "@/lib/i18n/client";

export interface TextPart {
  text: string;
  hit: boolean;
}

interface Hit {
  kind: "topic" | "lesson";
  title: string;
  track: string;
  trackTitle: string;
  stage: string;
  href: string;
  titleParts: TextPart[];
  snippetParts: TextPart[];
}

type Status = "idle" | "loading" | "done" | "error";

const DEBOUNCE_MS = 160;

/** Text with the matched words marked. */
export function Marked({ parts }: { parts: TextPart[] }) {
  return (
    <>
      {parts.map((p, i) =>
        p.hit ? (
          <mark key={i} className="bg-mustard-soft text-ink px-[1px]">
            {p.text}
          </mark>
        ) : (
          <span key={i}>{p.text}</span>
        )
      )}
    </>
  );
}

function isTypingTarget(el: EventTarget | null): boolean {
  if (!(el instanceof HTMLElement)) return false;
  return el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) || Boolean(el.closest("[role=textbox], .monaco-editor"));
}

/**
 * The header search: type to see the best 8 topics, arrows to move, Enter to open.
 * Enter with nothing picked opens the full results page. Ctrl K, ⌘K or "/" jumps here from anywhere.
 * On a phone it opens across the full width of the screen.
 */
export function SearchBox({ className = "" }: { className?: string }) {
  const t = useT();
  const router = useRouter();
  const listId = useId();
  const inputRef = useRef<HTMLInputElement>(null);
  const boxRef = useRef<HTMLDivElement>(null);
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const [hits, setHits] = useState<Hit[]>([]);
  const [status, setStatus] = useState<Status>("idle");
  const [active, setActive] = useState(-1);

  // Keyboard shortcut from anywhere on the page.
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const combo = (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k";
      const slash = e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey && !isTypingTarget(e.target);
      if (!combo && !slash) return;
      e.preventDefault();
      inputRef.current?.focus();
      inputRef.current?.select();
      setOpen(true);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // Close when focus or a click goes elsewhere.
  useEffect(() => {
    if (!open) return;
    function onDown(e: PointerEvent) {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("pointerdown", onDown);
    return () => document.removeEventListener("pointerdown", onDown);
  }, [open]);

  // Debounced fetch; a newer query cancels the one in flight.
  useEffect(() => {
    const query = q.trim();
    if (!query) return;
    const ctrl = new AbortController();
    const timer = window.setTimeout(async () => {
      setStatus("loading");
      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(query.slice(0, 80))}`, { signal: ctrl.signal });
        if (!res.ok) throw new Error(String(res.status));
        const data = (await res.json()) as { hits: Hit[] };
        setHits(data.hits);
        setActive(-1);
        setStatus("done");
      } catch (err) {
        if (ctrl.signal.aborted) return;
        console.warn("[search]", err);
        setStatus("error");
      }
    }, DEBOUNCE_MS);
    return () => {
      ctrl.abort();
      window.clearTimeout(timer);
    };
  }, [q]);

  const close = useCallback(() => {
    setOpen(false);
    setActive(-1);
    inputRef.current?.blur();
  }, []);

  function go(href: string) {
    close();
    router.push(href);
  }

  function onChange(value: string) {
    setQ(value);
    setOpen(true);
    if (!value.trim()) {
      setHits([]);
      setStatus("idle");
      setActive(-1);
    }
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setOpen(true);
      if (hits.length) setActive((a) => (a + 1) % hits.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      if (hits.length) setActive((a) => (a <= 0 ? hits.length - 1 : a - 1));
    } else if (e.key === "Enter") {
      e.preventDefault();
      const query = q.trim();
      if (active >= 0 && hits[active]) go(hits[active].href);
      else if (query) go(`/search?q=${encodeURIComponent(query.slice(0, 80))}`);
    } else if (e.key === "Escape") {
      e.preventDefault();
      close();
    }
  }

  const query = q.trim();
  const showList = open && query.length > 0;
  const optionId = (i: number) => `${listId}-opt-${i}`;

  return (
    <div
      ref={boxRef}
      className={`relative ${open ? "max-md:fixed max-md:inset-x-0 max-md:top-0 max-md:z-50 max-md:bg-paper max-md:p-3 max-md:border-b-[1.5px] max-md:border-ink" : ""} ${className}`}
    >
      <div className="flex items-center gap-2">
        <label className="relative flex-1 min-w-0 block">
          <span className="sr-only">{t("search.label")}</span>
          <Search size={16} aria-hidden className="absolute left-2.5 top-1/2 -translate-y-1/2 text-ink-3 pointer-events-none" />
          <input
            ref={inputRef}
            type="search"
            role="combobox"
            aria-expanded={showList}
            aria-controls={listId}
            aria-autocomplete="list"
            aria-activedescendant={showList && active >= 0 ? optionId(active) : undefined}
            autoComplete="off"
            spellCheck={false}
            enterKeyHint="search"
            maxLength={80}
            value={q}
            placeholder={t("search.placeholder")}
            title={t("search.shortcut")}
            onChange={(e) => onChange(e.target.value)}
            onFocus={() => setOpen(true)}
            onKeyDown={onKeyDown}
            className={`w-full min-w-[96px] border-[1.5px] border-ink bg-card text-ink text-[15px] pl-8 ${q ? "pr-8" : "pr-2 md:pr-8"} py-[6px] outline-none focus:shadow-[3px_3px_0_var(--color-red)] transition-[width] ${open ? "md:w-[300px]" : "md:w-[160px] xl:w-[200px]"} [&::-webkit-search-cancel-button]:hidden`}
          />
          {!open && (
            <kbd className="hidden md:block absolute right-2 top-1/2 -translate-y-1/2 font-mono text-[11.5px] text-ink-3 border border-rule px-1.5 leading-[18px] pointer-events-none">
              /
            </kbd>
          )}
        </label>
        {open && (
          <button type="button" onClick={close} className="md:hidden p-2 text-ink-2 hover:text-ink" aria-label={t("search.close")}>
            <X size={20} aria-hidden />
          </button>
        )}
      </div>

      {showList && (
        <div className="absolute max-md:left-3 max-md:right-3 md:right-0 md:w-[440px] top-full mt-2 sheet shadow-[4px_4px_0_var(--color-shadow)] z-50 enter">
          <ul id={listId} role="listbox" aria-label={t("search.label")} className="max-h-[min(70vh,520px)] overflow-y-auto overscroll-contain">
            {hits.map((h, i) => (
              <li
                key={h.href}
                id={optionId(i)}
                role="option"
                aria-selected={i === active}
                onPointerDown={(e) => e.preventDefault()}
                onClick={() => go(h.href)}
                onMouseEnter={() => setActive(i)}
                className={`px-4 py-3 cursor-pointer border-b border-rule last:border-b-0 ${i === active ? "bg-paper-3" : ""}`}
              >
                <span className="block font-semibold text-[15px] leading-snug">
                  <Marked parts={h.titleParts} />
                </span>
                <span className="mt-0.5 block text-[13.5px] text-ink-2 line-clamp-2">
                  <Marked parts={h.snippetParts} />
                </span>
                <span className="mt-1 block font-mono text-[11.5px] tracking-wide text-ink-3 uppercase">
                  {h.trackTitle} · {h.kind === "lesson" ? t("search.lesson") : h.stage}
                </span>
              </li>
            ))}
          </ul>
          {status === "loading" && hits.length === 0 && <p className="px-4 py-3 text-[14px] text-ink-3">{t("search.loading")}</p>}
          {status === "done" && hits.length === 0 && <p className="px-4 py-3 text-[14px] text-ink-2">{t("search.none")}</p>}
          {status === "error" && (
            <p className="px-4 py-3 text-[14px] text-red" role="alert">
              {t("search.error")}
            </p>
          )}
          <button
            type="button"
            onPointerDown={(e) => e.preventDefault()}
            onClick={() => go(`/search?q=${encodeURIComponent(query.slice(0, 80))}`)}
            className="w-full text-left px-4 py-2.5 border-t-[1.5px] border-ink bg-paper-3 text-[14px] text-ink-2 hover:text-red transition-colors"
          >
            {t("search.seeAll")} →
          </button>
        </div>
      )}
      <p className="sr-only" aria-live="polite">
        {showList && status === "done" && hits.length === 0 ? t("search.none") : ""}
      </p>
    </div>
  );
}
