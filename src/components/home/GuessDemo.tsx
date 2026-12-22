"use client";

import { useState } from "react";
import { useT } from "@/lib/i18n/client";

const OPTIONS = ["[1, 2]", "[1, 2, 3]", "[3, 1, 2]", "Error"];
const RIGHT = 1;

/** The first step of every lesson, playable on the home page: guess, then see why. */
export function GuessDemo() {
  const tr = useT();
  const [pick, setPick] = useState<number | null>(null);
  const answered = pick !== null;

  return (
    <figure className="sheet p-6 md:p-7 relative" aria-label={tr("gd.try")}>
      <div className="flex items-center justify-between gap-3">
        <span className="tag">{tr("gd.tag")}</span>
        <span className="font-mono text-[13px] text-ink-3">{tr("gd.noSignup")}</span>
      </div>
      <p className="display text-[26px] mt-4">
        {tr("gd.q")} <em>{tr("gd.guess")}</em>
      </p>
      <pre className="codeblock mt-4 text-[15px]">
        <span className="block">
          <span className="ln">1</span>a = [1, 2]
        </span>
        <span className={answered ? "hl" : "block"}>
          <span className="ln">2</span>b = a
        </span>
        <span className="block">
          <span className="ln">3</span>b.append(3)
        </span>
        <span className="block">
          <span className="ln">4</span>print(a)
        </span>
      </pre>
      <div className="mt-4 grid grid-cols-2 gap-2.5" role="group" aria-label={tr("gd.yourGuess")}>
        {OPTIONS.map((o, i) => (
          <button
            key={o}
            type="button"
            className="choice"
            disabled={answered}
            onClick={() => setPick(i)}
            data-state={answered ? (i === RIGHT ? "right" : i === pick ? "wrong" : undefined) : undefined}
          >
            <span className="letter">{"ABCD"[i]}</span>
            {o}
          </button>
        ))}
      </div>
      <div className="reveal mt-1" data-open={answered}>
        <div>
          <div className="pt-4">
            <p className="flex items-center gap-3">
              {pick === RIGHT ? <span className="stamp text-moss">{tr("check.right")}</span> : <span className="stamp text-red">{tr("check.notQuite")}</span>}
              <button type="button" className="link-quiet text-[14px]" onClick={() => setPick(null)}>
                {tr("gd.again")}
              </button>
            </p>
            <p className="margin-note mt-4 text-[17px]">
              {tr("gd.why1")} <code className="font-mono not-italic">b</code> {tr("gd.why2")}{" "}
              <code className="font-mono not-italic">a</code> {tr("gd.why3")}
            </p>
            <p className="mt-3 text-[14px] text-ink-3">
              {tr("gd.trips")}
            </p>
          </div>
        </div>
      </div>
    </figure>
  );
}
