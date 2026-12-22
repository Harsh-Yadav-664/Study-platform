"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { useT } from "@/lib/i18n/client";
import { beginExam, beginSection, endExam } from "@/server/actions/exams";

type Kind = "oa-campus" | "oa-product" | "cert";

/** Starts a test (or reopens the one still running) and goes to it. */
export function StartExamButton({ kind, track, label, primary = true }: { kind: Kind; track: string; label: string; primary?: boolean }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  return (
    <div>
      <button
        type="button"
        className={`btn btn-sm ${primary ? "" : "btn-paper"}`}
        disabled={pending}
        onClick={() =>
          start(async () => {
            const r = await beginExam({ kind, track: track as "python" });
            if (r.ok) router.push(`/assess/${r.data.id}`);
            else setError(r.error);
          })
        }
      >
        {label} →
      </button>
      {error && (
        <p className="mt-2 text-[14.5px] text-red" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}

/** Starts the next section's timer. */
export function StartSectionButton({ id, index, label }: { id: string; index: number; label: string }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  return (
    <div>
      <button
        type="button"
        className="btn"
        disabled={pending}
        onClick={() =>
          start(async () => {
            const r = await beginSection({ id, index });
            if (r.ok) router.refresh();
            else setError(r.error);
          })
        }
      >
        {label} →
      </button>
      {error && (
        <p className="mt-2 text-[14.5px] text-red" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}

/** Ends the whole test now. */
export function EndExamButton({ id }: { id: string }) {
  const t = useT();
  const router = useRouter();
  const [sure, setSure] = useState(false);
  const [pending, start] = useTransition();
  if (!sure)
    return (
      <button type="button" className="link-quiet text-[14px]" onClick={() => setSure(true)}>
        {t("exam.endTest")}
      </button>
    );
  return (
    <span className="inline-flex flex-wrap items-center gap-3 text-[14.5px]">
      {t("exam.endSure")}
      <button
        type="button"
        className="btn btn-sm btn-paper"
        disabled={pending}
        onClick={() =>
          start(async () => {
            await endExam({ id });
            router.refresh();
          })
        }
      >
        {t("exam.endYes")}
      </button>
      <button type="button" className="link-quiet" onClick={() => setSure(false)}>
        {t("exam.keepGoing")}
      </button>
    </span>
  );
}

/** Copies a link to the clipboard. */
export function CopyLink({ url, label }: { url: string; label: string }) {
  const t = useT();
  const [copied, setCopied] = useState(false);
  return (
    <button
      type="button"
      className="btn btn-sm btn-paper"
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(url);
          setCopied(true);
          setTimeout(() => setCopied(false), 2000);
        } catch {
          window.prompt(label, url);
        }
      }}
    >
      {copied ? t("cert.copied") : label}
    </button>
  );
}
