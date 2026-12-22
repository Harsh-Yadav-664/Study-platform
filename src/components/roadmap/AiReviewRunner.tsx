"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import type { PublicCheck } from "@/server/roadmap";
import { CheckRunner } from "./CheckRunner";
import { useT } from "@/lib/i18n/client";

export function AiReviewRunner({ checks, seed }: { checks: PublicCheck[]; seed: string }) {
  const tr = useT();
  const router = useRouter();
  const [round, setRound] = useState(0);
  const [finished, setFinished] = useState(false);
  return (
    <div>
      <CheckRunner key={round} checks={checks} seed={`${seed}:${round}`} onFinished={() => setFinished(true)} doneLabel={tr("lesson.finish")} />
      {finished && (
        <button
          type="button"
          className="btn btn-sm btn-paper mt-4"
          onClick={() => {
            setFinished(false);
            setRound((r) => r + 1);
            router.refresh();
          }}
        >
          {tr("ai.another")}
        </button>
      )}
    </div>
  );
}
