"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { authClient } from "@/lib/auth-client";
import { setFocusTrack } from "@/server/actions/tracks";

const TRACKS = ["python", "ai-ml", "dsa", "cpp", "java", "cp"] as const;
const isTrack = (x: string): x is (typeof TRACKS)[number] => (TRACKS as readonly string[]).includes(x);

/**
 * Opens the full roadmap in one click, with no check and no setup questions.
 * A visitor without a session becomes a guest on the spot, so topic progress can be saved.
 */
export function OpenRoadmap({
  signedIn,
  track = "python",
  className = "btn",
  to,
  children,
}: {
  signedIn: boolean;
  track?: string;
  /** Where to go instead of the track's full roadmap, e.g. one topic */
  to?: string;
  className?: string;
  children: React.ReactNode;
}) {
  const router = useRouter();
  const [pending, start] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const href = to ?? `/roadmap?track=${track}&view=all`;

  if (signedIn) {
    return (
      <Link href={href} className={className}>
        {children}
      </Link>
    );
  }

  const go = () =>
    start(async () => {
      setError(null);
      const res = await authClient.signIn.anonymous();
      if (res.error) {
        setError("Couldn't open it just now. Please try again.");
        return;
      }
      // A new guest who opens a subject is focused on it, so Today, the daily challenge and plans follow it.
      if (isTrack(track)) await setFocusTrack({ track }).catch(() => null);
      router.push(href);
      router.refresh();
    });

  return (
    <>
      <button type="button" className={className} onClick={go} disabled={pending} aria-busy={pending}>
        {pending ? "Opening…" : children}
      </button>
      {error && (
        <span role="alert" className="block mt-2 text-[14px] text-red">
          {error}
        </span>
      )}
    </>
  );
}
