"use client";

import { useState } from "react";
import type { VideoMedia } from "@/content/roadmap/schema";
import { useT } from "@/lib/i18n/client";

function clock(s: number) {
  const m = Math.floor(s / 60);
  return `${m}:${String(s % 60).padStart(2, "0")}`;
}

/**
 * A YouTube talk, played in YouTube's own player (privacy-enhanced mode, as YouTube's embed terms allow).
 * Nothing loads from YouTube until the learner presses play. start/end clip a long talk to one part.
 */
export function VideoClip({ v, compact = false }: { v: VideoMedia; compact?: boolean }) {
  const [open, setOpen] = useState(false);
  const tr = useT();
  const clip = v.start !== null || v.end !== null;
  const params = new URLSearchParams({ rel: "0", autoplay: "1", modestbranding: "1" });
  if (v.start !== null) params.set("start", String(v.start));
  if (v.end !== null) params.set("end", String(v.end));
  const watch = `https://www.youtube.com/watch?v=${v.youtube}${v.start ? `&t=${v.start}s` : ""}`;

  return (
    <div className="video-card">
      {open ? (
        <div className="relative w-full aspect-video bg-code-bg rounded-md overflow-hidden enter">
          <iframe
            className="absolute inset-0 w-full h-full"
            src={`https://www.youtube-nocookie.com/embed/${v.youtube}?${params}`}
            title={v.title}
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            referrerPolicy="strict-origin-when-cross-origin"
            allowFullScreen
          />
        </div>
      ) : (
        <button type="button" onClick={() => setOpen(true)} className="video-play group" aria-label={`Play video: ${v.title}`}>
          <span className="video-play-icon" aria-hidden>
            ▶
          </span>
          <span className="text-left min-w-0">
            <span className="block font-semibold leading-snug group-hover:text-red transition-colors">{v.title}</span>
            <span className="block text-[13.5px] text-ink-3 mt-0.5">
              {v.by}
              {v.lang === "hi" && <> · {tr("video.inHindi")}</>}
              {clip && (
                <>
                  {" "}
                  · clip {clock(v.start ?? 0)}
                  {v.end !== null && `–${clock(v.end)}`}
                </>
              )}
            </span>
          </span>
        </button>
      )}
      {!compact && <p className="mt-2 text-[14.5px] text-ink-2">{v.why}</p>}
      <a href={watch} target="_blank" rel="noreferrer" className="link-quiet text-[13px] mt-1 inline-block">
        {tr("video.openYoutube")} ↗
      </a>
    </div>
  );
}
