import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { MapMeter } from "@/components/bits";
import { requireEnrolledUser } from "@/server/page-auth";
import { getProofView } from "@/server/views";
import { problemStates, statsFrom } from "@/server/problems";
import { problemTotals } from "@/content/problems";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function ProofPageBody() {
  const { user } = await requireEnrolledUser("/proof");
  const [v0, states] = await Promise.all([getProofView(user.id), problemStates(user.id)]);
  const v = v0!;
  const ps = statsFrom(states);
  const totalProblems = problemTotals().problems;
  const pct = Math.round(v.solo.rate * 100);
  const { lang, T, F } = pageT();
  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{T("pg.proof")} · {v.pathTitle}</p>
      <h1 className="display text-[40px] md:text-[48px] mt-2">
        {T("pf.title")} <em>{T("pf.titleEm")}</em>
      </h1>
      <PageIntro page="proof" className="mt-5" />

      <div className="mt-8 grid md:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="sheet p-6">
          <p className="kicker">{T("header.solvedAlone")}</p>
          <p className="display text-[56px] mt-1 leading-none">{v.solo.solvedAlone}</p>
          <p className="mt-2 text-[15px] text-ink-2">
            {F("pf.of", { n: v.solo.attempted })}
            {v.solo.attempted ? ` (${pct}%)` : ""}.
          </p>
        </div>
        <div className="sheet p-6">
          <p className="kicker">{T("pf.map")}</p>
          <p className="display text-[56px] mt-1 leading-none">
            {v.counts.known}
            <span className="text-[22px] text-ink-3 font-sans"> / {v.counts.total}</span>
          </p>
          <div className="mt-3">
            <MapMeter known={v.counts.known} shaky={v.counts.shaky} total={v.counts.total} lang={lang} />
          </div>
          <p className="mt-2 text-[15px] text-ink-2">{F("pf.proven", { n: v.counts.shaky })}</p>
        </div>
        <div className="sheet p-6">
          <p className="kicker">{T("nav.practice")}</p>
          <p className="display text-[56px] mt-1 leading-none">{v.practice.attempts}</p>
          <p className="mt-2 text-[15px] text-ink-2">
            {F(v.solo.activeDays === 1 ? "pf.answersOne" : "pf.answersMany", { n: v.solo.activeDays })}
          </p>
        </div>
        <div className="sheet p-6">
          <p className="kicker">{T("pf.problems")}</p>
          <p className="display text-[56px] mt-1 leading-none">
            {ps.solved}
            <span className="text-[22px] text-ink-3 font-sans"> / {totalProblems}</span>
          </p>
          <p className="mt-2 text-[15px] text-ink-2">
            {F("pf.problemsNote", {
              alone: ps.solvedAlone,
              easy: ps.byDifficulty.easy.solved,
              medium: ps.byDifficulty.medium.solved,
              hard: ps.byDifficulty.hard.solved,
            })}
          </p>
          <Link href="/problems" className="link-quiet text-[14px] mt-2 inline-block">
            {T("pf.problemsOpen")} →
          </Link>
        </div>
      </div>

      <div className="mt-12 grid lg:grid-cols-2 gap-10">
        <section>
          <h2 className="display text-[26px] border-b-[1.5px] border-ink pb-2">{T("pf.profile")}</h2>
          {v.mistakes.length === 0 ? (
            <p className="mt-4 text-ink-2">{T("pf.noPatterns")}</p>
          ) : (
            <ul className="mt-2">
              {v.mistakes.map((m) => (
                <li key={m.tag} className="flex items-center gap-4 py-3 border-b border-dashed border-rule">
                  <span className="font-mono text-[14px] w-8 text-right text-red">{m.count}×</span>
                  <span className="flex-1">{m.label}</span>
                </li>
              ))}
            </ul>
          )}
          <p className="mt-3 text-[14px] text-ink-3">{T("pf.coachUses")}</p>
        </section>
        <section>
          <h2 className="display text-[26px] border-b-[1.5px] border-ink pb-2">{T("pf.provenSkills")}</h2>
          {v.knownSkills.length === 0 ? (
            <p className="mt-4 text-ink-2">
              {T("pf.noneYet")}{" "}
              <Link href="/today" className="link-quiet">
                {T("pf.proveFamiliar")}
              </Link>
              .
            </p>
          ) : (
            <ul className="mt-3 flex flex-wrap gap-2">
              {v.knownSkills.map((s) => (
                <li key={s} className="flex items-center gap-2 border-[1.5px] border-ink bg-paper-2 px-3 py-1.5 text-[15px]">
                  <span className="sw sw-known" /> {s}
                </li>
              ))}
            </ul>
          )}
          <h3 className="display text-[22px] mt-10">{T("pf.rounds")}</h3>
          {v.interviews.length === 0 ? (
            <p className="mt-2 text-ink-2">
              {T("pf.noRounds")}{" "}
              <Link href="/interview" className="link-quiet">
                {T("pf.tryOne")}
              </Link>{" "}
              {T("pf.whenGreen")}
            </p>
          ) : (
            <ul className="mt-2 font-mono text-[14.5px]">
              {v.interviews.map((i) => (
                <li key={i.id} className="py-2 border-b border-dashed border-rule flex justify-between">
                  <span>{new Date(i.startedAt).toLocaleDateString("en-IN", { dateStyle: "medium", timeZone: "Asia/Kolkata" })}</span>
                  <span>{i.finished ? `${i.passed}/${i.total}` : T("pf.unfinished")}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}

export default async function ProofPage() {
  return inLang(() => ProofPageBody());
}
