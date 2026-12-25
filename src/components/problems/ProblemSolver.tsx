"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, useTransition } from "react";
import { CodeEditor } from "@/components/CodeEditor";
import { savePref } from "@/components/CodeTabs";
import { Markdown } from "@/components/Markdown";
import { authClient } from "@/lib/auth-client";
import { showProblemSolution, runProblemCustom, runProblemExamples, submitProblem, type CustomRun, type SubmitResult } from "@/server/actions/problems";
import type { TestRun } from "@/server/judge/tests";

type Lang = "python" | "cpp" | "java";
const LANGS: { id: Lang; label: string }[] = [
  { id: "python", label: "Python" },
  { id: "cpp", label: "C++" },
  { id: "java", label: "Java" },
];

const VERDICT: Record<TestRun["verdict"], string> = {
  accepted: "Accepted",
  wrong: "Wrong answer",
  runtime: "Runtime error",
  timeout: "Too slow (time limit)",
  compile: "Doesn't compile",
};

type Result =
  | { kind: "examples"; run: TestRun }
  | { kind: "submit"; res: SubmitResult }
  | { kind: "custom"; run: CustomRun }
  | { kind: "error"; message: string };

const key = (id: string, lang: Lang) => `lf-prob:${id}:${lang}`;
const helpKey = (id: string) => `lf-prob-helped:${id}`;

export function ProblemSolver({
  id,
  starter,
  saved,
  hints,
  complexity,
  testCount,
  exampleCount,
  signedIn,
  defaultLang,
  nextId,
}: {
  id: string;
  starter: Record<Lang, string>;
  saved: Partial<Record<Lang, string>>;
  hints: string[];
  complexity: string;
  testCount: number;
  exampleCount: number;
  signedIn: boolean;
  defaultLang: Lang;
  nextId?: string;
}) {
  const router = useRouter();
  const [lang, setLang] = useState<Lang>(defaultLang);
  const [code, setCode] = useState<Record<Lang, string>>(() => ({
    python: saved.python ?? starter.python,
    cpp: saved.cpp ?? starter.cpp,
    java: saved.java ?? starter.java,
  }));
  const [hintsShown, setHintsShown] = useState(0);
  const [helped, setHelped] = useState(false);
  const [solution, setSolution] = useState<{ approach: string; solution: Record<string, string> } | null>(null);
  const [askSolution, setAskSolution] = useState(false);
  const [custom, setCustom] = useState<string | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [pending, start] = useTransition();
  const [busy, setBusy] = useState<string | null>(null);

  // Drafts live in this browser, per problem and language.
  useEffect(() => {
    const drafts: Partial<Record<Lang, string>> = {};
    for (const l of LANGS) {
      const d = localStorage.getItem(key(id, l.id));
      if (d) drafts[l.id] = d;
    }
    // Reading this browser's saved drafts once on load: they can't be known on the server.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (Object.keys(drafts).length) setCode((c) => ({ ...c, ...drafts }));
    if (localStorage.getItem(helpKey(id))) setHelped(true);
  }, [id]);

  const edit = (v: string) => {
    setCode((c) => ({ ...c, [lang]: v }));
    localStorage.setItem(key(id, lang), v);
  };
  const pickLang = (l: Lang) => {
    setLang(l);
    savePref(l);
  };
  const markHelped = () => {
    setHelped(true);
    localStorage.setItem(helpKey(id), "1");
  };

  /** A visitor becomes a guest on the first run, so results can be saved. */
  async function ensureSession(): Promise<boolean> {
    if (signedIn) return true;
    const res = await authClient.signIn.anonymous();
    if (res.error) {
      setResult({ kind: "error", message: "Couldn't start a session just now. Please try again." });
      return false;
    }
    return true;
  }

  const act = (label: string, fn: () => Promise<void>) =>
    start(async () => {
      setBusy(label);
      try {
        if (!(await ensureSession())) return;
        await fn();
        if (!signedIn) router.refresh();
      } finally {
        setBusy(null);
      }
    });

  const runExamples = () =>
    act("run", async () => {
      const r = await runProblemExamples({ id, lang, code: code[lang] });
      setResult(r.ok ? { kind: "examples", run: r.data } : { kind: "error", message: r.error });
    });
  const submit = () =>
    act("submit", async () => {
      const r = await submitProblem({ id, lang, code: code[lang], helped });
      setResult(r.ok ? { kind: "submit", res: r.data } : { kind: "error", message: r.error });
      if (r.ok && r.data.run.verdict === "accepted") router.refresh();
    });
  const runCustom = () =>
    act("custom", async () => {
      const r = await runProblemCustom({ id, lang, code: code[lang], stdin: custom ?? "" });
      setResult(r.ok ? { kind: "custom", run: r.data } : { kind: "error", message: r.error });
    });
  const showSolution = () =>
    act("solution", async () => {
      const r = await showProblemSolution({ id });
      if (r.ok) {
        markHelped();
        setSolution(r.data);
        setAskSolution(false);
      } else setResult({ kind: "error", message: r.error });
    });

  return (
    <section className="min-w-0 xl:sticky xl:top-20 space-y-4" aria-label="Your solution">
      <div className="flex flex-wrap items-center gap-3">
        <div className="tabs flex-1" role="tablist" aria-label="Language">
          {LANGS.map((l) => (
            <button key={l.id} type="button" role="tab" aria-selected={lang === l.id} onClick={() => pickLang(l.id)}>
              {l.label}
            </button>
          ))}
        </div>
        <button
          type="button"
          className="link-quiet text-[14px]"
          onClick={() => {
            if (!confirm("Put the starter code back? Your changes in this language will be lost.")) return;
            localStorage.removeItem(key(id, lang));
            setCode((c) => ({ ...c, [lang]: starter[lang] }));
          }}
        >
          Reset code
        </button>
      </div>
      <CodeEditor value={code[lang]} onChange={edit} height={460} language={lang} ariaLabel={`Your ${lang} solution`} />
      <p className="text-[14px] text-ink-3">
        The starter reads the input and prints your answer. Fill in the function. Your draft is kept in this browser.
      </p>
      <div className="flex flex-wrap gap-3 items-center">
        <button type="button" className="btn btn-paper" onClick={runExamples} disabled={pending} aria-busy={busy === "run"}>
          {busy === "run" ? "Running…" : `Run ${exampleCount === 1 ? "the example" : `${exampleCount} examples`}`}
        </button>
        <button type="button" className="btn" onClick={submit} disabled={pending} aria-busy={busy === "submit"}>
          {busy === "submit" ? "Checking…" : `Submit: all ${testCount} tests`}
        </button>
        <button type="button" className="link-quiet text-[14px]" onClick={() => setCustom(custom === null ? "" : null)}>
          {custom === null ? "Try your own input" : "Hide your own input"}
        </button>
      </div>
      {custom !== null && (
        <div className="space-y-2">
          <textarea
            className="field font-mono text-[14px] h-[110px]"
            value={custom}
            onChange={(e) => setCustom(e.target.value)}
            placeholder="Type input in the same format as the examples"
            aria-label="Your own input"
            spellCheck={false}
          />
          <button type="button" className="btn btn-sm btn-paper" onClick={runCustom} disabled={pending}>
            {busy === "custom" ? "Running…" : "Run with this input"}
          </button>
        </div>
      )}

      {result && <ResultPanel result={result} nextId={nextId} />}

      <div className="sheet-soft p-4 space-y-3">
        <div className="flex flex-wrap items-center gap-3">
          <p className="font-semibold">Stuck?</p>
          {hintsShown < hints.length && (
            <button
              type="button"
              className="btn btn-sm btn-paper"
              onClick={() => {
                setHintsShown((n) => n + 1);
                markHelped();
              }}
            >
              Show hint {hintsShown + 1} of {hints.length}
            </button>
          )}
          {!solution && (
            <button type="button" className="link-quiet text-[14px]" onClick={() => setAskSolution(true)}>
              Show approach and solution
            </button>
          )}
        </div>
        {hintsShown > 0 && (
          <ol className="list-decimal pl-5 space-y-2 text-[15.5px]">
            {hints.slice(0, hintsShown).map((h, i) => (
              <li key={i}>
                <Markdown text={h} className="prose-lf" />
              </li>
            ))}
          </ol>
        )}
        {askSolution && !solution && (
          <div className="border-t border-rule pt-3 text-[15px]">
            <p>
              Try one more hint first? If you open the solution, solving this problem counts as solved with help, not on your own.
            </p>
            <div className="mt-2 flex gap-3">
              <button type="button" className="btn btn-sm" onClick={showSolution} disabled={pending}>
                {busy === "solution" ? "Opening…" : "Show it"}
              </button>
              <button type="button" className="btn btn-sm btn-paper" onClick={() => setAskSolution(false)}>
                Keep trying
              </button>
            </div>
          </div>
        )}
        {helped && !solution && <p className="text-[13.5px] text-ink-3">You opened help on this one, so a solve here counts as solved with help.</p>}
      </div>

      {solution && (
        <div className="sheet p-5 space-y-4">
          <div>
            <p className="kicker">Approach</p>
            <Markdown text={solution.approach} className="prose-lf mt-2 text-[16px]" />
            <p className="mt-2 font-mono text-[14px] text-ink-2">Complexity: {complexity}</p>
          </div>
          <div>
            <p className="kicker">Solution in {LANGS.find((l) => l.id === lang)?.label}</p>
            <pre className="codeblock mt-2 text-[13.5px] overflow-x-auto max-h-[480px]">{solution.solution[lang]}</pre>
            <p className="mt-2 text-[14px] text-ink-3">Switch the language tab above to see it in another language. Typing it out yourself helps it stick.</p>
          </div>
        </div>
      )}
    </section>
  );
}

function Out({ label, text }: { label: string; text: string }) {
  return (
    <div className="min-w-0">
      <p className="font-mono text-[12px] uppercase tracking-wide text-ink-3">{label}</p>
      <pre className="codeblock mt-1 text-[13.5px] overflow-x-auto max-h-[180px]">{text.trimEnd() || "(nothing printed)"}</pre>
    </div>
  );
}

function ResultPanel({ result, nextId }: { result: Result; nextId?: string }) {
  if (result.kind === "error") {
    return (
      <div role="alert" className="sheet-soft p-4 text-red text-[15px]">
        {result.message}
      </div>
    );
  }
  if (result.kind === "custom") {
    const r = result.run;
    return (
      <div role="status" className="sheet-soft p-4 space-y-2">
        <p className="font-semibold">
          {r.status === "ok" ? "Ran" : r.status === "compile" ? "Doesn't compile" : r.status === "timeout" ? "Too slow (time limit)" : "Runtime error"}
          {r.ms ? <span className="font-mono text-[13px] text-ink-3"> · {r.ms} ms</span> : null}
        </p>
        {r.status !== "compile" && <Out label="Output" text={r.stdout} />}
        {r.stderr && <Out label={r.status === "compile" ? "Compiler says" : "Errors"} text={r.stderr} />}
      </div>
    );
  }
  const run = result.kind === "examples" ? result.run : result.res.run;
  const ok = run.verdict === "accepted";
  return (
    <div role="status" className={`sheet-soft p-4 space-y-3 border-l-4 ${ok ? "border-l-moss" : "border-l-red"}`}>
      <p className="font-semibold text-[17px]">
        <span className={ok ? "text-moss" : "text-red"}>{result.kind === "examples" && ok ? "Examples pass" : VERDICT[run.verdict]}</span>
        <span className="font-mono text-[13.5px] text-ink-3">
          {" "}
          · {run.passed}/{run.total} {result.kind === "examples" ? "examples" : "tests"}
          {run.ms ? ` · slowest ${run.ms} ms` : ""}
        </span>
      </p>
      {result.kind === "submit" && ok && (
        <p className="text-[15.5px]">
          {result.res.firstSolve ? "Solved. It's on your progress now." : "Solved again."}{" "}
          {nextId && (
            <Link href={`/problems/${nextId}`} className="link-quiet underline">
              Next problem →
            </Link>
          )}
        </p>
      )}
      {result.kind === "submit" && !ok && run.verdict !== "compile" && (
        <p className="text-[15px] text-ink-2">
          Failed on test {(run.failedAt ?? 0) + 1}.{" "}
          {run.verdict === "timeout"
            ? "That test is a large input: the code needs a faster idea, not just tidier code."
            : result.res.failing
              ? "Here it is, so you can trace it."
              : "It's a large hidden test, so it isn't shown. Check edge cases: smallest input, duplicates, negatives, overflow."}
        </p>
      )}
      {result.kind === "submit" && result.res.failing && (
        <div className="grid sm:grid-cols-3 gap-3">
          <Out label="Input" text={result.res.failing.input} />
          <Out label="Expected" text={result.res.failing.expected} />
          <Out label="Your output" text={run.got ?? ""} />
        </div>
      )}
      {result.kind === "examples" && run.each && (
        <div className="space-y-3">
          {run.each.map((e, i) => (
            <div key={i}>
              <p className={`text-[14.5px] font-medium ${e.verdict === "accepted" ? "text-moss" : "text-red"}`}>
                Example {i + 1}: {e.verdict === "accepted" ? "matches" : VERDICT[e.verdict]}
              </p>
              {e.verdict !== "accepted" && <Out label="Your output" text={e.got} />}
              {e.stderr && <Out label="Errors" text={e.stderr} />}
            </div>
          ))}
        </div>
      )}
      {run.verdict === "compile" && run.stderr && <Out label="Compiler says" text={run.stderr} />}
      {result.kind === "submit" && run.verdict === "runtime" && run.stderr && <Out label="Errors" text={run.stderr} />}
    </div>
  );
}
