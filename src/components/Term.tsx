"use client";

import Link from "next/link";
import { useEffect, useId, useRef, useState } from "react";
import { useT } from "@/lib/i18n/client";

export interface TermInfo {
  id: string;
  term: string;
  hindi: string;
  line: string;
  example: string;
}

/**
 * A glossary word inside lesson text: dotted underline, tap (or hover, or focus) to see its
 * Hindi meaning, a one-line explanation and a tiny example. Escape or a tap outside closes it.
 */
export function Term({ info, children }: { info: TermInfo; children: React.ReactNode }) {
  const t = useT();
  const [open, setOpen] = useState(false);
  const id = useId();
  const box = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    const onDown = (e: PointerEvent) => {
      if (box.current && !box.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("pointerdown", onDown);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("pointerdown", onDown);
    };
  }, [open]);
  return (
    <span ref={box} className="relative inline" onMouseEnter={() => setOpen(true)} onMouseLeave={() => setOpen(false)}>
      <button
        type="button"
        className="term-word"
        aria-expanded={open}
        aria-describedby={open ? id : undefined}
        onClick={() => setOpen((o) => !o)}
        onFocus={() => setOpen(true)}
        onBlur={(e) => {
          if (!box.current?.contains(e.relatedTarget as Node)) setOpen(false);
        }}
      >
        {children}
      </button>
      {open && (
        <span id={id} role="tooltip" className="term-pop">
          <span className="block font-semibold">
            {info.term} <span className="font-normal text-ink-2">· {info.hindi}</span>
          </span>
          <span className="block mt-1">{info.line}</span>
          <code className="block mt-1.5 text-[13px]">{info.example}</code>
          <Link href={`/glossary#${info.id}`} className="block mt-1.5 text-[13px] link-quiet">
            {t("glossary.more")}
          </Link>
        </span>
      )}
    </span>
  );
}
