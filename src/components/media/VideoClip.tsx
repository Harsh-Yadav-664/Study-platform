"use client";

import { useEffect, useRef, useState } from "react";
import type { VideoMedia } from "@/content/roadmap/schema";
import { useT } from "@/lib/i18n/client";

function clock(s: number) {
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const ss = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${ss}` : `${m}:${ss}`;
}

/**
 * A YouTube talk, played in YouTube's own player (privacy-enhanced mode, as YouTube's embed terms allow).
 * Nothing loads from YouTube until the learner presses play. start/end clip a long talk to one part.
 * The player opens large, over the page: in the side column it would be too small to watch.
 */
export function VideoClip({ v, compact = false }: { v: VideoMedia; compact?: boolean }) {
  const [open, setOpen] = useState(false);
  const tr = useT();
  const clip = v.start !== null || v.end !== null;
  const params = new URLSearchParams({ rel: "0", autoplay: "1", modestbranding: "1" });
  if (v.start !== null) params.set("start", String(v.start));
  if (v.end !== null) params.set("end", String(v.end));
  const watch = `https://www.youtube.com/watch?v=${v.youtube}${v.start ? `&t=${v.start}s` : ""}`;

  const closeRef = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!open) return;
    closeRef.current?.focus();
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = prev;
    };
  }, [open]);

  const meta = (
    <>
      {v.by}
      {v.lang === "hi" && <> · {tr("video.inHindi")}</>}
      {clip && (
        <>
          {" "}
          ·{" "}
          {v.end !== null
            ? tr("video.part").replace("{t}", `${clock(v.start ?? 0)}–${clock(v.end)}`)
            : tr("video.from").replace("{t}", clock(v.start ?? 0))}
        </>
      )}
    </>
  );

  return (
    <div className="video-card">
      <button type="button" onClick={() => setOpen(true)} className="video-play group" aria-label={`Play video: ${v.title}`}>
        <span className="video-play-icon" aria-hidden>
          ▶
        </span>
        <span className="text-left min-w-0">
          <span className="block font-semibold leading-snug group-hover:text-red transition-colors">{v.title}</span>
          <span className="block text-[13.5px] text-ink-3 mt-0.5">{meta}</span>
        </span>
      </button>
      {open && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6 bg-black/80 enter"
          role="dialog"
          aria-modal="true"
          aria-label={v.title}
          onClick={(e) => e.target === e.currentTarget && setOpen(false)}
        >
          <div className="w-full max-w-[min(1200px,calc((100vh-170px)*16/9))]">
            <div className="flex items-start gap-4 mb-3 text-white">
              <div className="min-w-0 flex-1">
                <p className="font-semibold text-[17px] leading-snug">{v.title}</p>
                <p className="text-[14px] opacity-75">{meta}</p>
              </div>
              <button
                ref={closeRef}
                type="button"
                onClick={() => setOpen(false)}
                className="shrink-0 border border-white/60 px-3 py-1.5 text-[14px] hover:bg-white hover:text-black"
              >
                Close ✕
              </button>
            </div>
            <div className="relative w-full aspect-video bg-black">
              <iframe
                className="absolute inset-0 w-full h-full"
                src={`https://www.youtube-nocookie.com/embed/${v.youtube}?${params}`}
                title={v.title}
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                referrerPolicy="strict-origin-when-cross-origin"
                allowFullScreen
              />
            </div>
            <p className="mt-3 text-[14.5px] text-white/80">
              {v.why}{" "}
              <a href={watch} target="_blank" rel="noreferrer" className="underline">
                {tr("video.openYoutube")} ↗
              </a>
            </p>
          </div>
        </div>
      )}
      {!compact && <p className="mt-2 text-[14.5px] text-ink-2">{v.why}</p>}
      <a href={watch} target="_blank" rel="noreferrer" className="link-quiet text-[13px] mt-1 inline-block">
        {tr("video.openYoutube")} ↗
      </a>
    </div>
  );
}
