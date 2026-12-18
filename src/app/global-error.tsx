"use client";

import * as Sentry from "@sentry/nextjs";
import { useEffect } from "react";
import "./globals.css";

/** Last resort when the root layout itself fails. It replaces the whole page, so it brings its own html and body. */
export default function GlobalError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => {
    Sentry.captureException(error); // no-op unless a Sentry DSN is set
    console.error(error);
  }, [error]);

  return (
    <html lang="en">
      <body className="min-h-screen antialiased bg-paper text-ink">
        <main className="mx-auto max-w-[620px] px-5 py-16 md:py-24">
          <p className="kicker">LogicForge</p>
          <h1 className="display text-[40px] md:text-[52px] mt-2">
            Something went <em>wrong.</em>
          </h1>
          <p className="mt-5 text-[18px] text-ink-2">Your progress is saved. Try again in a moment.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <button className="btn" onClick={() => reset()}>
              Try again
            </button>
            {/* A plain link: the app's router may be what failed. */}
            {/* eslint-disable-next-line @next/next/no-html-link-for-pages */}
            <a href="/" className="btn btn-paper">
              Go home
            </a>
            <a href="/syllabus" className="btn btn-paper">
              See the roadmap
            </a>
          </div>
          {error.digest && <p className="mt-8 font-mono text-[13px] text-ink-3">Reference: {error.digest}</p>}
        </main>
      </body>
    </html>
  );
}
