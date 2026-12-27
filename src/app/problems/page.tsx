import type { Metadata } from "next";
import Link from "next/link";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { AppHeader } from "@/components/AppHeader";
import { allProblems, DIFFICULTIES, patternCounts, problemTotals } from "@/content/problems";
import { DIFF_CLASS, DIFF_LABEL } from "@/components/problems/labels";
import { inLang } from "@/lib/i18n/server";
import { getServerSession } from "@/server/auth";
import { problemStates, statsFrom } from "@/server/problems";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Coding problems: classic interview and contest practice",
  description:
    "Hundreds of classic interview and competitive-programming problems in our own words. Solve them in Python, C++ or Java, graded by hidden tests, with hints, an explained approach and solutions.",
  alternates: { canonical: "/problems" },
};


type Search = { difficulty?: string; pattern?: string; track?: string; status?: string; q?: string };

function href(cur: Search, change: Partial<Search>) {
  const next = { ...cur, ...change };
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(next)) if (v) qs.set(k, v);
  const s = qs.toString();
  return s ? `/problems?${s}` : "/problems";
}

async function ProblemsBody({ searchParams }: { searchParams: Promise<Search> }) {
  const sp = await searchParams;
  const session = await getServerSession();
  const states = session ? await problemStates(session.user.id) : new Map();
  const all = allProblems();
  const totals = problemTotals();
  const stats = statsFrom(states, all);
  const patterns = patternCounts(4);
  const q = (sp.q ?? "").trim().toLowerCase();
  const list = all.filter(
    (p) =>
      (!sp.difficulty || p.difficulty === sp.difficulty) &&
      (!sp.pattern || p.patterns.includes(sp.pattern)) &&
      (!sp.track || p.track === sp.track) &&
      (!sp.status ||
        (sp.status === "solved" ? states.get(p.id)?.solved : sp.status === "todo" ? !states.get(p.id)?.solved : true)) &&
      (!q || p.title.toLowerCase().includes(q) || p.patterns.some((x) => x.includes(q)))
  );

  const chip = (on: boolean) =>
    `px-3 py-1.5 border-[1.5px] text-[14px] ${on ? "border-ink bg-ink text-paper" : "border-rule text-ink-2 hover:border-ink"}`;

  return (
    <div className="min-h-screen">
      {session ? <AppHeader user={session.user} /> : <SiteHeader signedIn={false} />}
      <main className="mx-auto max-w-[1200px] px-5 md:px-8 py-12 md:py-16">
        <p className="kicker">Practice</p>
        <h1 className="display text-[40px] md:text-[56px] mt-3">
          Coding problems. <em>Graded for real.</em>
        </h1>
        <p className="mt-4 text-[18px] text-ink-2 max-w-[64ch]">
          {totals.problems} classic interview and contest problems, written in our own words. Solve each one in Python, C++ or Java.
          Hidden tests check your code, including big inputs that catch slow solutions. Hints come one at a time, and the
          explained approach and solutions are there when you want them.
        </p>

        {session && (
          <div className="mt-6 flex flex-wrap gap-6 font-mono text-[14px]">
            <span>
              Solved <b className="font-display text-[22px]">{stats.solved}</b> / {totals.problems}
            </span>
            {DIFFICULTIES.map((d) => (
              <span key={d} className={DIFF_CLASS[d]}>
                {DIFF_LABEL[d]} {stats.byDifficulty[d].solved}/{stats.byDifficulty[d].total}
              </span>
            ))}
            <span className="text-ink-3">Solved without help: {stats.solvedAlone}</span>
          </div>
        )}

        <form action="/problems" className="mt-8 flex flex-wrap gap-3 items-center">
          {Object.entries(sp)
            .filter(([k, v]) => k !== "q" && v)
            .map(([k, v]) => (
              <input key={k} type="hidden" name={k} value={v} />
            ))}
          <input name="q" defaultValue={sp.q ?? ""} placeholder="Search problems or patterns" className="field max-w-[360px]" aria-label="Search problems" />
          <button className="btn btn-sm">Search</button>
        </form>

        <div className="mt-5 space-y-3">
          <div className="flex flex-wrap gap-2" aria-label="Difficulty">
            <Link className={chip(!sp.difficulty)} href={href(sp, { difficulty: undefined })}>
              All levels
            </Link>
            {DIFFICULTIES.map((d) => (
              <Link key={d} className={chip(sp.difficulty === d)} href={href(sp, { difficulty: d })}>
                {DIFF_LABEL[d]} · {totals[d]}
              </Link>
            ))}
            <span className="w-4" />
            <Link className={chip(!sp.track)} href={href(sp, { track: undefined })}>
              Interview and contest
            </Link>
            <Link className={chip(sp.track === "dsa")} href={href(sp, { track: "dsa" })}>
              Interview style
            </Link>
            <Link className={chip(sp.track === "cp")} href={href(sp, { track: "cp" })}>
              Contest style
            </Link>
            {session && (
              <>
                <span className="w-4" />
                <Link className={chip(sp.status === "todo")} href={href(sp, { status: sp.status === "todo" ? undefined : "todo" })}>
                  Not solved yet
                </Link>
                <Link className={chip(sp.status === "solved")} href={href(sp, { status: sp.status === "solved" ? undefined : "solved" })}>
                  Solved
                </Link>
              </>
            )}
          </div>
          <div className="flex flex-wrap gap-2" aria-label="Pattern">
            <Link className={chip(!sp.pattern)} href={href(sp, { pattern: undefined })}>
              Every pattern
            </Link>
            {patterns.map((p) => (
              <Link key={p.pattern} className={chip(sp.pattern === p.pattern)} href={href(sp, { pattern: p.pattern })}>
                {p.pattern} · {p.n}
              </Link>
            ))}
          </div>
        </div>

        <p className="mt-8 font-mono text-[13px] text-ink-3">
          {list.length === all.length ? `${list.length} problems` : `${list.length} of ${all.length} problems`}
        </p>
        <ol className="mt-2 border-t-[1.5px] border-ink">
          {list.map((p) => {
            const st = states.get(p.id);
            return (
              <li key={p.id} className="border-b border-dashed border-rule">
                <Link href={`/problems/${p.id}`} className="grid grid-cols-[28px_minmax(0,1fr)_auto] sm:grid-cols-[28px_minmax(0,1fr)_200px_90px] gap-x-4 items-center py-3 hover:bg-paper-2 px-1">
                  <span aria-label={st?.solved ? "Solved" : st?.tried ? "Tried" : "Not tried"} className={st?.solved ? "text-moss" : "text-ink-3"}>
                    {st?.solved ? "✓" : st?.tried ? "·" : ""}
                  </span>
                  <span className="text-[16.5px] font-medium truncate">{p.title}</span>
                  <span className="hidden sm:block text-[13.5px] text-ink-3 truncate">{p.patterns.slice(0, 3).join(" · ")}</span>
                  <span className={`text-[14px] font-mono text-right ${DIFF_CLASS[p.difficulty]}`}>{DIFF_LABEL[p.difficulty]}</span>
                </Link>
              </li>
            );
          })}
        </ol>
        {list.length === 0 && <p className="mt-6 text-ink-3">No problems match. Try fewer filters.</p>}
        <p className="mt-10 text-[14px] text-ink-3 max-w-[70ch]">
          Every problem here is our own writing: the classic ideas are common knowledge, but the stories, examples and tests are
          LogicForge&apos;s. We don&apos;t claim any company asked a problem.
        </p>
      </main>
      <SiteFooter />
    </div>
  );
}

export default async function ProblemsPage(props: Parameters<typeof ProblemsBody>[0]) {
  return inLang(() => ProblemsBody(props));
}
