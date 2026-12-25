"use client";

import { Play } from "lucide-react";
import { useState, useSyncExternalStore } from "react";
import type { CodeLang } from "@/content/roadmap/schema";
import { useT } from "@/lib/i18n/client";
import { runInBrowser } from "@/lib/pyodideClient";
import { runExample } from "@/server/actions/run";

export const LANG_LABEL: Record<CodeLang, string> = { python: "Python", cpp: "C++", java: "Java" };

/** Markdown fence info ("cpp", "c++", "java", "py"...) to a language we know, or null. */
export function fenceLang(info: string): CodeLang | null {
  const x = info.trim().toLowerCase();
  if (x === "python" || x === "py" || x === "python3") return "python";
  if (x === "cpp" || x === "c++" || x === "cc" || x === "cxx") return "cpp";
  if (x === "java") return "java";
  return null;
}

/* The learner's pick of code language for tabbed examples. A display preference only, kept in the browser. */
const PREF_KEY = "lf_code_lang";
const PREF_EVENT = "lf-code-lang";
function readPref(): CodeLang | null {
  try {
    const v = window.localStorage.getItem(PREF_KEY);
    return v === "python" || v === "cpp" || v === "java" ? v : null;
  } catch {
    return null;
  }
}
function subscribe(cb: () => void) {
  window.addEventListener(PREF_EVENT, cb);
  window.addEventListener("storage", cb);
  return () => {
    window.removeEventListener(PREF_EVENT, cb);
    window.removeEventListener("storage", cb);
  };
}
export function savePref(lang: CodeLang) {
  try {
    window.localStorage.setItem(PREF_KEY, lang);
  } catch {
    // private mode: the pick just isn't remembered
  }
  // The server reads the same pick to keep DSA questions in this language (src/server/codeLang.ts).
  document.cookie = `${PREF_KEY}=${lang}; path=/; max-age=31536000; samesite=lax`;
  window.dispatchEvent(new Event(PREF_EVENT));
}

type RunState = { kind: "idle" } | { kind: "running" } | { kind: "done"; out: string; err: string; tone: "ok" | "bad" } | { kind: "error"; message: string };

/**
 * One code example, or the same example in several languages as tabs. With `run`, a Run button
 * runs Python in the browser and C++/Java on the code judge (where the site has one).
 */
export function CodeTabs({ variants, run = false }: { variants: { lang: CodeLang | null; code: string }[]; run?: boolean }) {
  const tr = useT();
  const pref = useSyncExternalStore(subscribe, readPref, () => null);
  const [picked, setPicked] = useState<number | null>(null);
  const [state, setState] = useState<RunState>({ kind: "idle" });
  const prefIndex = pref ? variants.findIndex((v) => v.lang === pref) : -1;
  const idx = picked ?? (prefIndex >= 0 ? prefIndex : 0);
  const cur = variants[idx];
  const tabs = variants.length > 1;

  async function onRun() {
    if (!cur.lang) return;
    setState({ kind: "running" });
    if (cur.lang === "python") {
      const r = await runInBrowser(cur.code, [], /\bimport (numpy|pandas)|\bfrom (numpy|pandas)/.test(cur.code));
      if (r.kind === "timeout") return setState({ kind: "done", out: "", err: tr("ex.timeout"), tone: "bad" });
      if (r.kind === "error") return setState({ kind: "error", message: r.message });
      const e = r.result.error;
      return setState({ kind: "done", out: r.result.stdout, err: e ? `${e.type}: ${e.message}` : "", tone: e ? "bad" : "ok" });
    }
    const res = await runExample({ lang: cur.lang, code: cur.code });
    if (!res.ok) return setState({ kind: "error", message: res.error });
    const d = res.data;
    if (d.status === "timeout") return setState({ kind: "done", out: "", err: tr("ex.timeout"), tone: "bad" });
    if (d.status === "compile") return setState({ kind: "done", out: "", err: `${tr("ex.compileError")}\n${d.stderr}`, tone: "bad" });
    setState({ kind: "done", out: d.stdout, err: d.status === "runtime" ? d.stderr || tr("ex.crashed") : "", tone: d.status === "ok" ? "ok" : "bad" });
  }

  const showLabel = tabs || (cur.lang !== null && cur.lang !== "python");
  return (
    <div className="my-3">
      {(showLabel || run) && (
        <div className="flex items-center justify-between gap-2 mb-1">
          <div className="flex gap-1" role={tabs ? "tablist" : undefined}>
            {tabs
              ? variants.map((v, j) => (
                  <button
                    key={j}
                    type="button"
                    role="tab"
                    aria-selected={j === idx}
                    className={`btn btn-sm ${j === idx ? "btn-ink" : "btn-paper"} !px-2.5 !py-0.5 text-[13px]`}
                    onClick={() => {
                      setPicked(j);
                      setState({ kind: "idle" });
                      if (v.lang) savePref(v.lang);
                    }}
                  >
                    {v.lang ? LANG_LABEL[v.lang] : tr("ex.code")}
                  </button>
                ))
              : showLabel && cur.lang && <span className="tag text-[12px]">{LANG_LABEL[cur.lang]}</span>}
          </div>
          {run && cur.lang && (
            <button type="button" className="link-quiet text-[13.5px] inline-flex items-center gap-1" onClick={onRun} disabled={state.kind === "running"}>
              <Play size={13} aria-hidden /> {state.kind === "running" ? tr("ex.running") : tr("ex.run")}
            </button>
          )}
        </div>
      )}
      <pre className="codeblock !my-0 text-[14.5px]" data-lang={cur.lang ?? undefined}>
        {cur.code}
      </pre>
      {state.kind === "done" && (
        <pre className={`codeblock !my-0 !mt-1 text-[13.5px] ${state.tone === "bad" ? "text-red" : ""}`} aria-live="polite" aria-label={tr("ex.output")}>
          {[state.out.trimEnd(), state.err.trim()].filter(Boolean).join("\n") || tr("ex.noOutput")}
        </pre>
      )}
      {state.kind === "error" && (
        <p className="mt-1 text-[13.5px] text-ink-3" role="status">
          {state.message}
        </p>
      )}
    </div>
  );
}
