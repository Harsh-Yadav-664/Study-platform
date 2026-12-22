import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { MapMeter } from "@/components/bits";
import { requireEnrolledUser } from "@/server/page-auth";
import { getProofView } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

async function ProofPageBody() {
  const { user } = await requireEnrolledUser("/proof");
  const v = (await getProofView(user.id))!;
  const pct = Math.round(v.solo.rate * 100);
  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">Proof · {v.pathTitle}</p>
      <h1 className="display text-[40px] md:text-[48px] mt-2">
        Not hours watched. <em>Problems solved alone.</em>
      </h1>
      <PageIntro page="proof" className="mt-5" />

      <div className="mt-8 grid md:grid-cols-3 gap-5">
        <div className="sheet p-6">
          <p className="kicker">Solved alone</p>
          <p className="display text-[56px] mt-1 leading-none">{v.solo.solvedAlone}</p>
          <p className="mt-2 text-[15px] text-ink-2">
            of {v.solo.attempted} first tries on solo checks, reviews and interviews{v.solo.attempted ? ` (${pct}%)` : ""}.
          </p>
        </div>
        <div className="sheet p-6">
          <p className="kicker">Map</p>
          <p className="display text-[56px] mt-1 leading-none">
            {v.counts.known}
            <span className="text-[22px] text-ink-3 font-sans"> / {v.counts.total}</span>
          </p>
          <div className="mt-3">
            <MapMeter known={v.counts.known} shaky={v.counts.shaky} total={v.counts.total} />
          </div>
          <p className="mt-2 text-[15px] text-ink-2">skills proven, {v.counts.shaky} shaky</p>
        </div>
        <div className="sheet p-6">
          <p className="kicker">Practice</p>
          <p className="display text-[56px] mt-1 leading-none">{v.practice.attempts}</p>
          <p className="mt-2 text-[15px] text-ink-2">
            answers given, on {v.solo.activeDays} day{v.solo.activeDays === 1 ? "" : "s"}. Practice counts here, not on the map.
          </p>
        </div>
      </div>

      <div className="mt-12 grid lg:grid-cols-2 gap-10">
        <section>
          <h2 className="display text-[26px] border-b-[1.5px] border-ink pb-2">Your mistake profile</h2>
          {v.mistakes.length === 0 ? (
            <p className="mt-4 text-ink-2">No patterns yet. They show up after a few lessons.</p>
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
          <p className="mt-3 text-[14px] text-ink-3">The coach uses this list to point out when you hit the same trap again.</p>
        </section>
        <section>
          <h2 className="display text-[26px] border-b-[1.5px] border-ink pb-2">Proven skills</h2>
          {v.knownSkills.length === 0 ? (
            <p className="mt-4 text-ink-2">
              None yet. Finish a lesson&apos;s solo check or <Link href="/today" className="link-quiet">prove a familiar skill</Link>.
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
          <h3 className="display text-[22px] mt-10">Interview rounds</h3>
          {v.interviews.length === 0 ? (
            <p className="mt-2 text-ink-2">
              No rounds yet. <Link href="/interview" className="link-quiet">Try one</Link> when a few skills are green.
            </p>
          ) : (
            <ul className="mt-2 font-mono text-[14.5px]">
              {v.interviews.map((i) => (
                <li key={i.id} className="py-2 border-b border-dashed border-rule flex justify-between">
                  <span>{new Date(i.startedAt).toLocaleDateString("en-IN", { dateStyle: "medium", timeZone: "Asia/Kolkata" })}</span>
                  <span>{i.finished ? `${i.passed}/${i.total}` : "unfinished"}</span>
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
