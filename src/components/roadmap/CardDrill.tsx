"use client";

import Link from "next/link";
import { useState, useTransition } from "react";
import { rateInterviewCard } from "@/server/actions/roadmap";
import type { CardDrillView } from "@/server/roadmap";
import { Markdown } from "../Markdown";

const RATINGS = [
  { id: "again", label: "Missed it" },
  { id: "hard", label: "Shaky" },
  { id: "good", label: "Got it" },
  { id: "easy", label: "Easy" },
] as const;

export function CardDrill({ cards }: { cards: CardDrillView["cards"] }) {
  const [i, setI] = useState(0);
  const [open, setOpen] = useState(false);
  const [tally, setTally] = useState({ missed: 0, got: 0 });
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();
  const card = cards[i];

  function rate(r: (typeof RATINGS)[number]["id"]) {
    setError(null);
    start(async () => {
      const res = await rateInterviewCard({ cardId: card.id, rating: r });
      if (!res.ok) {
        setError(res.error);
        return;
      }
      setTally((t) => (r === "again" ? { ...t, missed: t.missed + 1 } : { ...t, got: t.got + 1 }));
      setOpen(false);
      setI((n) => n + 1);
    });
  }

  if (!card) {
    return (
      <div className="sheet p-6 enter">
        <span className="stamp text-moss">Done</span>
        <p className="mt-3 text-[16px]">
          {tally.got} answered, {tally.missed} to see again soon. Missed ones come back first, in a different wording.
        </p>
        <Link href="/roadmap" className="btn btn-sm mt-4">
          Back to the roadmap
        </Link>
      </div>
    );
  }

  return (
    <div className="sheet p-5 md:p-7">
      <div className="flex justify-between gap-4 font-mono text-[13px] text-ink-3">
        <Link href={`/roadmap/${card.topicId}`} className="hover:text-red">
          {card.topicTitle}
        </Link>
        <span>
          {i + 1} / {cards.length}
        </span>
      </div>
      <div key={card.id} className="enter">
        {(card.trap || card.reworded) && (
          <p className="mt-4 font-mono text-[12.5px] tracking-wide text-red">
            {[card.trap && "TRICK QUESTION", card.reworded && "ASKED ANOTHER WAY"].filter(Boolean).join(" · ")}
          </p>
        )}
        <Markdown text={card.prompt} className="mt-2 display !font-normal text-[22px] md:text-[24px] leading-snug" />
        {!open ? (
          <div className="mt-6 flex flex-wrap items-center gap-4">
            <button type="button" className="btn" onClick={() => setOpen(true)}>
              Show the answer
            </button>
            <span className="text-[14.5px] text-ink-3">Say your answer out loud first, like in the room.</span>
          </div>
        ) : (
          <div className="mt-6 enter">
            <div className="border-l-[3px] border-moss pl-4 text-[16.5px]">
              <Markdown text={card.a} />
            </div>
            <p className="kicker mt-6">How did you do?</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {RATINGS.map((r) => (
                <button key={r.id} type="button" className={`btn btn-sm ${r.id === "again" ? "" : "btn-paper"}`} disabled={pending} onClick={() => rate(r.id)}>
                  {r.label}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
      {error && <p className="mt-3 text-[15px] text-red">{error}</p>}
    </div>
  );
}
