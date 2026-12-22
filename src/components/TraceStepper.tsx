"use client";

import { useState } from "react";
import type { Skill } from "@/content/schema";
import { CodeBlock } from "./Markdown";
import { useT } from "@/lib/i18n/client";

export function TraceStepper({ trace }: { trace: Skill["trace"] }) {
  const tr = useT();
  const [i, setI] = useState(0);
  const step = trace.steps[i];
  const vars = Object.entries(step.vars);
  return (
    <div className="sheet p-5">
      <div className="flex items-center justify-between gap-3">
        <p className="kicker">{tr("trace.traceIt")} · {trace.title}</p>
        <p className="font-mono text-[13px] text-ink-3">
          {tr("trace.step")} {i + 1} / {trace.steps.length}
        </p>
      </div>
      <div className="mt-3 grid md:grid-cols-[1.3fr_1fr] gap-4">
        <CodeBlock code={trace.code} highlight={step.line} className="text-[14.5px]" />
        <div className="space-y-3">
          <div>
            <p className="kicker mb-1">{tr("trace.varsNow")}</p>
            {vars.length === 0 ? (
              <p className="text-[14px] text-ink-3">{tr("trace.noneYet")}</p>
            ) : (
              <table className="w-full font-mono text-[14px] border-collapse">
                <tbody>
                  {vars.map(([k, val]) => (
                    <tr key={k} className="border-b border-rule">
                      <td className="py-1 pr-3 text-ink-2">{k}</td>
                      <td className="py-1 break-all">{val}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
          {step.out !== undefined && step.out !== "" && (
            <div>
              <p className="kicker mb-1">{tr("trace.printed")}</p>
              <pre className="font-mono text-[14px] bg-card border border-rule px-2 py-1 whitespace-pre-wrap">{step.out}</pre>
            </div>
          )}
          <p className="margin-note text-[17px]">{step.note}</p>
        </div>
      </div>
      <div className="mt-4 flex gap-3">
        <button className="btn btn-paper btn-sm" onClick={() => setI((x) => Math.max(0, x - 1))} disabled={i === 0}>
          ← {tr("trace.back")}
        </button>
        <button
          className="btn btn-ink btn-sm"
          onClick={() => setI((x) => Math.min(trace.steps.length - 1, x + 1))}
          disabled={i === trace.steps.length - 1}
        >
          {tr("trace.nextLine")} →
        </button>
      </div>
    </div>
  );
}
