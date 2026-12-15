"use client";

import { useState } from "react";

const OPTIONS = ["[1, 2]", "[1, 2, 3]", "[3, 1, 2]", "Error"];
const RIGHT = 1;

/** The first step of every lesson, playable on the home page: guess, then see why. */
export function GuessDemo() {
  const [pick, setPick] = useState<number | null>(null);
  const answered = pick !== null;

  return (
    <figure className="sheet p-6 md:p-7 relative" aria-label="Try a question">
      <div className="flex items-center justify-between gap-3">
        <span className="tag">TRY ONE · PREDICT</span>
        <span className="font-mono text-[13px] text-ink-3">no sign-up</span>
      </div>
      <p className="display text-[26px] mt-4">
        What does this print? <em>Guess first.</em>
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
      <div className="mt-4 grid grid-cols-2 gap-2.5" role="group" aria-label="Your guess">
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
              {pick === RIGHT ? <span className="stamp text-moss">Right</span> : <span className="stamp text-red">Not quite</span>}
              <button type="button" className="link-quiet text-[14px]" onClick={() => setPick(null)}>
                Try again
              </button>
            </p>
            <p className="margin-note mt-4 text-[17px]">
              Line 2 doesn&apos;t copy the list. It gives the same list a second name, so changing <code className="font-mono not-italic">b</code>{" "}
              changes <code className="font-mono not-italic">a</code>.
            </p>
            <p className="mt-3 text-[14px] text-ink-3">
              This trips up most people in interviews. On LogicForge it&apos;s step one of the topic on copying and aliasing.
            </p>
          </div>
        </div>
      </div>
    </figure>
  );
}
