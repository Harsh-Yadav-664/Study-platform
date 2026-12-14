"use client";

import { useLayoutEffect, useRef } from "react";

/** Tabs with an underline that slides to the active one. */
export function Tabs<T extends string>({
  tabs,
  value,
  onChange,
  label,
}: {
  tabs: { id: T; label: string; note?: string }[];
  value: T;
  onChange: (id: T) => void;
  label: string;
}) {
  const refs = useRef(new Map<T, HTMLButtonElement>());
  const bar = useRef<HTMLSpanElement>(null);

  // Move the underline under the active tab (a style change, so no extra render).
  useLayoutEffect(() => {
    const el = refs.current.get(value);
    if (!el || !bar.current) return;
    bar.current.style.width = `${el.offsetWidth}px`;
    bar.current.style.transform = `translateX(${el.offsetLeft}px)`;
  }, [value, tabs.length]);

  return (
    <div className="tabs" role="tablist" aria-label={label}>
      {tabs.map((t) => (
        <button
          key={t.id}
          ref={(el) => {
            if (el) refs.current.set(t.id, el);
          }}
          role="tab"
          type="button"
          aria-selected={t.id === value}
          onClick={() => onChange(t.id)}
        >
          {t.label}
          {t.note && <span className="ml-2 font-mono text-[11.5px] text-ink-4">{t.note}</span>}
        </button>
      ))}
      <span ref={bar} className="tab-bar" style={{ left: 0, width: 0 }} aria-hidden />
    </div>
  );
}
