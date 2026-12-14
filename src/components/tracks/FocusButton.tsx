"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import type { TrackId } from "@/content/tracks";
import { setFocusTrack } from "@/server/actions/tracks";

/** Make a track the one Today, Roadmap and Plan open on. */
export function FocusButton({ track, title }: { track: TrackId; title: string }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  return (
    <span className="inline-flex flex-col gap-1">
      <button
        type="button"
        className="btn btn-sm btn-paper"
        disabled={pending}
        onClick={() =>
          start(async () => {
            setError(null);
            const r = await setFocusTrack({ track });
            if (!r.ok) setError(r.error);
            else router.refresh();
          })
        }
      >
        Focus on {title}
      </button>
      {error && <span className="text-[13px] text-red">{error}</span>}
    </span>
  );
}
