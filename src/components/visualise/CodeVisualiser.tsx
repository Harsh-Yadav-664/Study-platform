"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { CodeEditor } from "@/components/CodeEditor";
import { CodeBlock } from "@/components/Markdown";
import { tf } from "@/lib/i18n";
import { useLang, useT } from "@/lib/i18n/client";
import { traceInBrowser, warmBrowserPython, type TraceOutcome } from "@/lib/pyodideClient";
import type { TraceStep, TraceVar } from "@/lib/python/trace";

export const VIS_STORAGE_KEY = "lf-visualise-code";

/** Names that point at one object in this step, keyed by the object's id. */
export function aliasGroups(step: TraceStep): Map<number, string[]> {
  const byRef = new Map<number, string[]>();
  step.stack.forEach((f, fi) =>
    f.vars.forEach((v) => {
      if (v.ref === undefined) return;
      const label = fi === step.stack.length - 1 || step.stack.length === 1 ? v.name : `${f.name}.${v.name}`;
      byRef.set(v.ref, [...(byRef.get(v.ref) ?? []), label]);
    })
  );
  for (const [k, names] of byRef) if (names.length < 2) byRef.delete(k);
  return byRef;
}

/**
 * Write or paste Python, press Visualise, then step through it: the line about to run, every
 * variable in every frame on the stack, which names share one object, and what has been printed.
 * Runs in the browser only, with the same 5-second limit as Run.
 */
export function CodeVisualiser({ initial, samples }: { initial: string; samples: { label: string; code: string }[] }) {
  const t = useT();
  const lang = useLang();
  const [code, setCode] = useState(initial);
  const [trace, setTrace] = useState<{ code: string; out: TraceOutcome } | null>(null);
  const [at, setAt] = useState(0);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    warmBrowserPython();
    try {
      const handed = window.sessionStorage.getItem(VIS_STORAGE_KEY);
      if (handed) {
        window.sessionStorage.removeItem(VIS_STORAGE_KEY);
        // Code handed over from an exercise ("Visualise my code"): read once, after mount.
        // eslint-disable-next-line react-hooks/set-state-in-effect
        setCode(handed);
      }
    } catch {
      // storage off: start from the sample
    }
  }, []);

  const steps = trace?.out.kind === "result" ? trace.out.result.steps : [];
  const step = steps[at];
  const last = steps.length - 1;

  const go = useCallback((i: number) => setAt(Math.max(0, Math.min(last, i))), [last]);

  useEffect(() => {
    if (!steps.length) return;
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement | null;
      if (el && (el.isContentEditable || /input|textarea|select/i.test(el.tagName))) return;
      if (e.key === "ArrowRight") go(at + 1);
      if (e.key === "ArrowLeft") go(at - 1);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [at, go, steps.length]);

  async function visualise() {
    setRunning(true);
    const out = await traceInBrowser(code);
    setTrace({ code, out });
    setAt(0);
    setRunning(false);
  }

  const aliases = useMemo(() => (step ? aliasGroups(step) : new Map<number, string[]>()), [step]);

  return (
    <div>
      <div className="flex flex-wrap items-center gap-2">
        <span className="kicker mr-1">{t("vis.samples")}</span>
        {samples.map((s) => (
          <button key={s.label} type="button" className="px-3 py-1.5 border-[1.5px] border-rule text-[14px] hover:border-ink" onClick={() => setCode(s.code)}>
            {s.label}
          </button>
        ))}
      </div>
      <div className="mt-3">
        <CodeEditor value={code} onChange={setCode} height={240} ariaLabel={t("vis.editor")} />
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button type="button" className="btn" onClick={visualise} disabled={running || !code.trim()}>
          {running ? t("vis.running") : t("vis.run")}
        </button>
        <span className="text-[14px] text-ink-3">{t("vis.note")}</span>
      </div>

      {trace?.out.kind === "timeout" && <p className="mt-4 text-red">{t("vis.timeout")}</p>}
      {trace?.out.kind === "error" && <p className="mt-4 text-red">{trace.out.message}</p>}
      {trace?.out.kind === "result" && steps.length === 0 && trace.out.result.error && (
        <p className="mt-4 text-red font-mono text-[14.5px]">
          {trace.out.result.error.type}: {trace.out.result.error.message}
          {trace.out.result.error.line ? ` (${tf(lang, "vis.line", { n: trace.out.result.error.line })})` : ""}
        </p>
      )}

      {step && trace?.out.kind === "result" && (
        <section className="mt-6 grid lg:grid-cols-[1.1fr_1fr] gap-5" aria-label={t("vis.stepper")}>
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <button type="button" className="btn btn-sm btn-paper" onClick={() => go(0)} disabled={at === 0} aria-label={t("vis.first")}>
                ⏮
              </button>
              <button type="button" className="btn btn-sm btn-paper" onClick={() => go(at - 1)} disabled={at === 0}>
                ← {t("vis.back")}
              </button>
              <button type="button" className="btn btn-sm" onClick={() => go(at + 1)} disabled={at === last}>
                {t("vis.forward")} →
              </button>
              <button type="button" className="btn btn-sm btn-paper" onClick={() => go(last)} disabled={at === last} aria-label={t("vis.last")}>
                ⏭
              </button>
              <span className="font-mono text-[13.5px] text-ink-3" aria-live="polite">
                {tf(lang, "vis.stepOf", { n: at + 1, total: steps.length })}
              </span>
            </div>
            <input
              type="range"
              min={0}
              max={last}
              value={at}
              onChange={(e) => go(Number(e.target.value))}
              className="mt-3 w-full"
              aria-label={t("vis.scrub")}
            />
            <CodeBlock code={trace.code} highlight={step.line} className="mt-3 text-[14.5px]" />
            <p className="mt-2 text-[14.5px] text-ink-2">
              {step.event === "return"
                ? step.ret !== undefined
                  ? tf(lang, "vis.returning", { name: step.stack[step.stack.length - 1]?.name ?? "", value: step.ret })
                  : t("vis.finished")
                : step.event === "exception" && trace.out.result.error
                  ? `${trace.out.result.error.type}: ${trace.out.result.error.message}`
                  : tf(lang, "vis.aboutToRun", { n: step.line })}
            </p>
            {trace.out.result.truncated && at === last && <p className="mt-2 text-[14px] text-mustard">{t("vis.truncated")}</p>}
          </div>
          <div className="min-w-0 space-y-4">
            <div>
              <h3 className="kicker">{t("vis.frames")}</h3>
              <div className="mt-2 space-y-3">
                {[...step.stack].reverse().map((f, i) => (
                  <div key={`${f.name}-${i}`} className={`border-[1.5px] p-3 ${i === 0 ? "border-ink" : "border-rule"}`}>
                    <p className="font-mono text-[13.5px] font-semibold">
                      {f.name === "main" ? t("vis.main") : `${f.name}()`} <span className="font-normal text-ink-3">· {tf(lang, "vis.line", { n: f.line })}</span>
                    </p>
                    {f.vars.length === 0 ? (
                      <p className="mt-1 text-[14px] text-ink-3">{t("vis.noVars")}</p>
                    ) : (
                      <table className="mt-2 w-full text-[14px]">
                        <tbody>
                          {f.vars.map((v) => (
                            <VarRow key={v.name} v={v} shared={v.ref !== undefined ? aliases.get(v.ref) : undefined} />
                          ))}
                        </tbody>
                      </table>
                    )}
                  </div>
                ))}
              </div>
            </div>
            <div>
              <h3 className="kicker">{t("vis.output")}</h3>
              <pre className="codeblock mt-2 text-[14px] min-h-[3em] whitespace-pre-wrap">{step.out || " "}</pre>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}

function VarRow({ v, shared }: { v: TraceVar; shared?: string[] }) {
  const t = useT();
  const lang = useLang();
  const others = shared?.filter((n) => n !== v.name && !n.endsWith(`.${v.name}`));
  return (
    <tr className="border-b border-rule align-top">
      <td className="py-1 pr-2 font-mono font-semibold whitespace-nowrap">{v.name}</td>
      <td className="py-1 pr-2 font-mono break-all">{v.repr}</td>
      <td className="py-1 text-[12.5px] text-ink-3 whitespace-nowrap">
        {v.type}
        {others && others.length > 0 && (
          <span className="block text-red" title={t("vis.aliasTitle")}>
            {tf(lang, "vis.sameAs", { names: others.join(", ") })}
          </span>
        )}
      </td>
    </tr>
  );
}
