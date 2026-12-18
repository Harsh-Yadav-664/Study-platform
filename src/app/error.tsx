"use client";

import Link from "next/link";
import * as Sentry from "@sentry/nextjs";
import { useEffect } from "react";

/** Shown when a page fails. Nothing from the error reaches the screen except its reference code. */
export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => {
    Sentry.captureException(error); // no-op unless a Sentry DSN is set
    console.error(error);
  }, [error]);

  return (
    <main className="mx-auto max-w-[620px] px-5 py-16 md:py-24">
      <p className="kicker">Something broke</p>
      <h1 className="display text-[40px] md:text-[52px] mt-2">
        That didn&apos;t <em>load.</em>
      </h1>
      <p className="mt-5 text-[18px] text-ink-2">Your progress is saved. Try again, and if it keeps happening, come back in a few minutes.</p>
      <div className="mt-8 flex flex-wrap gap-3">
        <button className="btn" onClick={() => reset()}>
          Try again
        </button>
        <Link href="/" className="btn btn-paper">
          Go home
        </Link>
        <Link href="/syllabus" className="btn btn-paper">
          See the roadmap
        </Link>
      </div>
      {error.digest && <p className="mt-8 font-mono text-[13px] text-ink-3">Reference: {error.digest}</p>}
    </main>
  );
}
