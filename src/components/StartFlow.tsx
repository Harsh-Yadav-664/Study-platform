"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { authClient } from "@/lib/auth-client";
import { saveSetup } from "@/server/actions";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import type { PathId } from "@/content/schema";
import { tf } from "@/lib/i18n";
import { useLang, useT } from "@/lib/i18n/client";
import type { DictKey } from "@/lib/i18n";

/** Every subject's roadmap opens in one click, no check needed. */
const SUBJECTS: [string, string, string][] = [
  ["python", "Python", "Python"],
  ["ai-ml", "AI and ML", "AI और ML"],
  ["dsa", "DSA", "DSA"],
  ["cpp", "C++", "C++"],
  ["java", "Java", "Java"],
  ["cp", "Competitive coding", "Competitive coding"],
];

const NEXT_LABEL: Partial<Record<string, DictKey>> = {
  "/check": "start.next.check",
  "/plan/job": "start.next.job",
  "/plan": "start.next.plan",
  "/roadmap": "start.next.roadmap",
};

const MINUTES: { v: number; note: DictKey }[] = [
  { v: 15, note: "start.min.15" },
  { v: 30, note: "start.min.30" },
  { v: 45, note: "start.min.45" },
  { v: 90, note: "start.min.90" },
];

export function StartFlow({
  paths,
  hasSession,
  next = "/check",
}: {
  paths: { id: PathId; title: string; blurb: string; skills: number }[];
  hasSession: boolean;
  /** Where to go after setup: the check by default, or the page that sent them here (checked by the page). */
  next?: string;
}) {
  const router = useRouter();
  const t = useT();
  const lang = useLang();
  const [pathId, setPathId] = useState<PathId | null>(null);
  const [minutes, setMinutes] = useState(30);
  const [date, setDate] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  const go = () =>
    start(async () => {
      if (!pathId) return;
      setError(null);
      if (!hasSession) {
        const res = await authClient.signIn.anonymous();
        if (res.error) {
          setError(t("start.sessionError"));
          return;
        }
      }
      const r = await saveSetup({ pathId, dailyMinutes: minutes, targetDate: date || null });
      if (!r.ok) return setError(r.error);
      router.push(next);
      router.refresh();
    });

  return (
    <main className="mx-auto max-w-[1000px] px-5 md:px-8 py-12">
      {next === "/plan/job" && (
        <p className="mb-6 dashed px-4 py-3 text-[15.5px] max-w-[64ch]">
          {t("start.jobFirst")}
        </p>
      )}
      {!hasSession && next !== "/plan/job" && (
        <div className="mb-10 sheet p-5 md:p-6">
          <p className="display text-[23px] md:text-[26px]">{t("start.lookTitle")}</p>
          <p className="mt-1 text-[15.5px] text-ink-2">{t("start.lookBody")}</p>
          <div className="mt-4 flex flex-wrap gap-2.5">
            {SUBJECTS.map(([id, en, hi]) => (
              <OpenRoadmap key={id} signedIn={hasSession} track={id} className="btn btn-paper text-[15.5px] px-4 py-2 whitespace-nowrap">
                {lang === "hi" ? hi : en} →
              </OpenRoadmap>
            ))}
          </div>
        </div>
      )}
      {hasSession && next !== "/plan/job" && (
        <div className="mb-10 dashed px-4 py-3 text-[15.5px] max-w-[70ch]">
          <p className="font-semibold">{t("start.goalFirstTitle")}</p>
          <p className="mt-1 text-ink-2">
            {t("start.goalFirstBody")}{" "}
            <Link href="/roadmap?view=all" className="link-quiet font-semibold">
              {t("start.goalFirstBack")}
            </Link>
          </p>
        </div>
      )}
      <p className="kicker">{t("start.step1")}</p>
      <h1 className="display text-[38px] md:text-[48px] mt-3">
        {t("start.goalHeading")} <em>{t("start.goalHeadingEm")}</em> {t("start.goalHeadingEnd")}
      </h1>
      <p className="mt-3 text-ink-2 max-w-[60ch]">
        {t("start.goalBody")}
      </p>
      <div className="mt-8 grid sm:grid-cols-2 gap-4" role="radiogroup" aria-label={t("start.goalLabel")}>
        {paths.map((p) => (
          <button
            key={p.id}
            type="button"
            role="radio"
            aria-checked={pathId === p.id}
            onClick={() => setPathId(p.id)}
            className="choice !font-sans !block !p-5"
            data-selected={pathId === p.id}
          >
            <span className="display text-[22px] block">{p.title}</span>
            <span className="block mt-1.5 text-[15.5px] text-ink-2 whitespace-normal">{p.blurb}</span>
            <span className="block mt-3 font-mono text-[13px] text-ink-3">{tf(lang, "start.skills", { n: p.skills })}</span>
          </button>
        ))}
      </div>

      <div className={`mt-12 transition-opacity ${pathId ? "opacity-100" : "opacity-40 pointer-events-none"}`}>
        <p className="kicker">{t("start.step2")}</p>
        <h2 className="display text-[30px] mt-2">{t("start.timeHeading")}</h2>
        <p className="mt-2 text-ink-2">{t("start.timeBody")}</p>
        <div className="mt-5 flex flex-wrap gap-3" role="radiogroup" aria-label={t("start.timeLabel")}>
          {MINUTES.map((m) => (
            <button
              key={m.v}
              type="button"
              role="radio"
              aria-checked={minutes === m.v}
              onClick={() => setMinutes(m.v)}
              className="choice !w-auto !font-sans !block !px-5"
              data-selected={minutes === m.v}
            >
              <span className="font-semibold block">{tf(lang, "start.minutes", { n: m.v })}</span>
              <span className="text-[13.5px] text-ink-3">{t(m.note)}</span>
            </button>
          ))}
        </div>
        <label className="mt-8 block max-w-[320px]">
          <span className="text-[15px] font-medium">{t("start.dateLabel")}</span>
          <input type="date" className="field mt-2" value={date} onChange={(e) => setDate(e.target.value)} />
          <span className="text-[13.5px] text-ink-3 mt-1 block">{t("start.dateHint")}</span>
        </label>
        <div className="mt-10 flex flex-wrap items-center gap-4">
          <button type="button" className="btn text-[17px] px-6 py-3" disabled={!pathId || pending} onClick={go}>
            {pending ? t("start.settingUp") : t(NEXT_LABEL[next] ?? "start.next.go")}
          </button>
          {!hasSession && <span className="text-[14px] text-ink-3">{t("start.guestNote")}</span>}
        </div>
        {error && <p className="mt-4 border-l-4 border-red pl-3 text-[15px]">{error}</p>}
      </div>
    </main>
  );
}
