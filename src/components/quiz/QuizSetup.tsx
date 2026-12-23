"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import type { DictKey } from "@/lib/i18n";
import { useT } from "@/lib/i18n/client";

export type SetupScope = "all" | "stage" | "studied" | "weak" | "mixed";

export interface SetupTrack {
  id: string;
  title: string;
  stages: { no: number; title: string; topics: number }[];
  /** Topics the learner has read or checked, and how many of those are weak */
  studied: number;
  weak: number;
}

export interface SetupValues {
  track: string;
  scope: SetupScope;
  stage: number | null;
  count: 10 | 20;
}

const SCOPES: { id: SetupScope; label: DictKey; note: DictKey }[] = [
  { id: "all", label: "quiz.scope.all", note: "quiz.scope.allNote" },
  { id: "stage", label: "quiz.scope.stage", note: "quiz.scope.stageNote" },
  { id: "studied", label: "quiz.scope.studied", note: "quiz.scope.studiedNote" },
  { id: "weak", label: "quiz.scope.weak", note: "quiz.scope.weakNote" },
  { id: "mixed", label: "quiz.scope.mixed", note: "quiz.scope.mixedNote" },
];

/** Builds the address of a quiz with these settings. Client only: the quiz page has its own copy. */
function quizHref(v: SetupValues): string {
  const p = new URLSearchParams({ track: v.track, scope: v.scope, count: String(v.count) });
  if (v.scope === "stage" && v.stage !== null) p.set("stage", String(v.stage));
  return `/quiz?${p.toString()}`;
}

function Tile({
  selected,
  onSelect,
  name,
  title,
  note,
  badge,
}: {
  selected: boolean;
  onSelect: () => void;
  name: string;
  title: string;
  note?: string;
  badge?: string;
}) {
  return (
    <label
      className={`flex flex-col gap-1 p-3.5 cursor-pointer border-[1.5px] transition-[box-shadow,background] duration-150 has-[:focus-visible]:shadow-[3px_3px_0_var(--color-red)] ${
        selected ? "border-ink bg-card shadow-[3px_3px_0_var(--color-red)]" : "border-rule bg-paper-2 hover:border-ink"
      }`}
    >
      <input type="radio" name={name} checked={selected} onChange={onSelect} className="sr-only" />
      <span className="flex items-baseline justify-between gap-2">
        <span className="font-semibold text-[16px]">{title}</span>
        {badge && <span className="font-mono text-[12px] text-ink-3">{badge}</span>}
      </span>
      {note && <span className="text-[14px] text-ink-2">{note}</span>}
    </label>
  );
}

/** Pick a subject, where the questions come from and how many, then start. */
export function QuizSetup({ tracks, initial }: { tracks: SetupTrack[]; initial: SetupValues }) {
  const t = useT();
  const router = useRouter();
  const [v, setV] = useState<SetupValues>(initial);
  const track = tracks.find((x) => x.id === v.track) ?? tracks[0];
  const stage = v.stage !== null && track.stages.some((s) => s.no === v.stage) ? v.stage : (track.stages[0]?.no ?? null);
  const count = (n: number) => t("quiz.topicsN").replace("{n}", String(n));

  function submit(e: React.FormEvent) {
    e.preventDefault();
    router.push(quizHref({ ...v, track: track.id, stage }));
  }

  return (
    <form onSubmit={submit} className="sheet p-5 md:p-7 max-w-[820px] enter">
      {tracks.length > 1 && (
        <fieldset>
          <legend className="kicker">{t("quiz.track")}</legend>
          <div className="mt-2.5 grid grid-cols-2 gap-3">
            {tracks.map((tr) => (
              <Tile key={tr.id} name="track" title={tr.title} selected={tr.id === track.id} onSelect={() => setV({ ...v, track: tr.id, stage: null })} />
            ))}
          </div>
        </fieldset>
      )}

      <fieldset className={tracks.length > 1 ? "mt-6" : ""}>
        <legend className="kicker">{t("quiz.scope")}</legend>
        <div className="mt-2.5 grid sm:grid-cols-2 gap-3">
          {SCOPES.map((s) => (
            <Tile
              key={s.id}
              name="scope"
              title={t(s.label)}
              note={t(s.note)}
              badge={s.id === "studied" || s.id === "mixed" ? count(track.studied) : s.id === "weak" ? count(track.weak) : undefined}
              selected={v.scope === s.id}
              onSelect={() => setV({ ...v, scope: s.id })}
            />
          ))}
        </div>
      </fieldset>

      {v.scope === "stage" && (
        <label className="mt-5 block max-w-[480px] enter">
          <span className="kicker">{t("quiz.stage")}</span>
          <select
            className="field mt-2"
            value={stage ?? ""}
            onChange={(e) => setV({ ...v, stage: Number(e.target.value) })}
          >
            {track.stages.map((s) => (
              <option key={s.no} value={s.no}>
                {s.no}. {s.title} ({count(s.topics)})
              </option>
            ))}
          </select>
        </label>
      )}

      <fieldset className="mt-6">
        <legend className="kicker">{t("quiz.count")}</legend>
        <div className="mt-2.5 flex gap-3">
          {([10, 20] as const).map((n) => (
            <div key={n} className="w-[150px]">
              <Tile name="count" title={t("quiz.countN").replace("{n}", String(n))} selected={v.count === n} onSelect={() => setV({ ...v, count: n })} />
            </div>
          ))}
        </div>
      </fieldset>

      <button type="submit" className="btn mt-7">
        {t("quiz.start")} →
      </button>
    </form>
  );
}
