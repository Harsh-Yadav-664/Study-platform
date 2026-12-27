import type { Metadata } from "next";
import { cookies } from "next/headers";
import Link from "next/link";
import { notFound } from "next/navigation";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { AppHeader } from "@/components/AppHeader";
import { InlineMd, Markdown } from "@/components/Markdown";
import { ProblemSolver } from "@/components/problems/ProblemSolver";
import { DIFF_CLASS, DIFF_LABEL } from "@/components/problems/labels";
import { allProblems, getProblem, PROBLEM_LANGS, type ProblemLang } from "@/content/problems";
import { getTopic } from "@/content/roadmap";
import { inLang } from "@/lib/i18n/server";
import { getServerSession } from "@/server/auth";
import { CODE_LANG_COOKIE } from "@/server/codeLang";
import { lastCode, problemStates } from "@/server/problems";

export const dynamic = "force-dynamic";

type Params = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const p = getProblem((await params).id);
  if (!p) return {};
  const first = p.statement.replace(/[`*_#>]/g, "").split(/\n\n/)[0].slice(0, 150);
  return {
    title: `${p.title}: ${DIFF_LABEL[p.difficulty]} ${p.patterns[0]} problem`,
    description: `${first} Solve it in Python, C++ or Java with hidden tests, hints and an explained approach.`,
    alternates: { canonical: `/problems/${p.id}` },
  };
}

function Sample({ label, text }: { label: string; text: string }) {
  return (
    <div className="min-w-0">
      <p className="font-mono text-[12.5px] uppercase tracking-wide text-ink-3">{label}</p>
      <pre className="codeblock mt-1 text-[14px] overflow-x-auto max-h-[220px]">{text.trimEnd()}</pre>
    </div>
  );
}

async function ProblemBody({ params }: Params) {
  const { id } = await params;
  const p = getProblem(id);
  if (!p) notFound();
  const session = await getServerSession();
  const [states, saved] = session ? await Promise.all([problemStates(session.user.id), lastCode(session.user.id, p.id)]) : [new Map(), {}];
  const state = states.get(p.id);
  const pref = (await cookies()).get(CODE_LANG_COOKIE)?.value;
  const defaultLang: ProblemLang = (PROBLEM_LANGS as readonly string[]).includes(pref ?? "") ? (pref as ProblemLang) : "python";
  const list = allProblems();
  const at = list.findIndex((x) => x.id === p.id);
  const prev = list[at - 1];
  const next = list[at + 1];
  const related = p.related.map((t) => getTopic(t)).filter((t) => t !== undefined);

  return (
    <div className="min-h-screen">
      {session ? <AppHeader user={session.user} /> : <SiteHeader signedIn={false} />}
      <main className="mx-auto max-w-[1360px] px-5 md:px-8 py-8 md:py-10">
        <nav className="flex items-center gap-3 text-[14px] text-ink-3">
          <Link href="/problems" className="link-quiet">
            ← All problems
          </Link>
          <span className="ml-auto flex gap-4">
            {prev && (
              <Link href={`/problems/${prev.id}`} className="link-quiet">
                ← Previous
              </Link>
            )}
            {next && (
              <Link href={`/problems/${next.id}`} className="link-quiet">
                Next →
              </Link>
            )}
          </span>
        </nav>
        <div className="mt-4 grid xl:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] gap-8 xl:gap-10 items-start">
          <article className="min-w-0">
            <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
              <h1 className="display text-[32px] md:text-[40px]">{p.title}</h1>
              {state?.solved && <span className="text-moss font-mono text-[14px]">✓ Solved{state.solvedAlone ? " without help" : ""}</span>}
            </div>
            <p className="mt-2 font-mono text-[13.5px] text-ink-3">
              <span className={DIFF_CLASS[p.difficulty]}>{DIFF_LABEL[p.difficulty]}</span> · {p.track === "cp" ? "Contest style" : "Interview style"} ·{" "}
              {p.patterns.join(" · ")}
            </p>
            <Markdown text={p.statement} className="prose-lf mt-5 text-[16.5px]" />
            <h2 className="mt-7 font-semibold text-[17px]">Input</h2>
            <Markdown text={p.input} className="prose-lf mt-1 text-[16px]" />
            <h2 className="mt-5 font-semibold text-[17px]">Output</h2>
            <Markdown text={p.output} className="prose-lf mt-1 text-[16px]" />
            <h2 className="mt-5 font-semibold text-[17px]">Limits</h2>
            <ul className="mt-1 list-disc pl-6 text-[15.5px] text-ink-2 space-y-0.5">
              {p.constraints.map((c) => (
                <li key={c}>
                  <InlineMd text={c} />
                </li>
              ))}
            </ul>
            {p.examples.map((ex, i) => (
              <div key={i} className="mt-6">
                <h2 className="font-semibold text-[17px]">Example {i + 1}</h2>
                <div className="mt-2 grid sm:grid-cols-2 gap-3">
                  <Sample label="Input" text={ex.input} />
                  <Sample label="Output" text={ex.output} />
                </div>
              </div>
            ))}
            {related.length > 0 && (
              <p className="mt-8 text-[15px] text-ink-2">
                Learn the idea first:{" "}
                {related.map((t, i) => (
                  <span key={t.id}>
                    {i > 0 && " · "}
                    <Link href={`/roadmap/${t.id}`} className="link-quiet underline">
                      {t.title}
                    </Link>
                  </span>
                ))}
              </p>
            )}
          </article>
          <ProblemSolver
            id={p.id}
            starter={p.starter}
            saved={saved}
            hints={p.hints}
            complexity={p.complexity}
            testCount={p.testCount}
            exampleCount={p.examples.length}
            signedIn={Boolean(session)}
            defaultLang={defaultLang}
            nextId={next?.id}
          />
        </div>
      </main>
      <SiteFooter />
    </div>
  );
}

export default async function ProblemPage(props: Params) {
  return inLang(() => ProblemBody(props));
}
