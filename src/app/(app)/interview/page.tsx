import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { JudgeNotice } from "@/components/bits";
import { StartInterviewButton } from "@/components/InterviewRoom";
import { judgeMode } from "@/server/judge";
import { requireEnrolledUser } from "@/server/page-auth";
import { getInterviewList } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

async function InterviewLobbyBody() {
  const { user } = await requireEnrolledUser("/interview");
  const past = await getInterviewList(user.id);
  const judge = judgeMode();
  return (
    <div className="mx-auto max-w-[900px] px-5 md:px-12 py-10">
      <p className="kicker">Interview room</p>
      <h1 className="display text-[40px] md:text-[48px] mt-2">
        Thirty minutes. Three problems. <em>No help.</em>
      </h1>
      <PageIntro page="interview" className="mt-5" />
      <ul className="mt-6 space-y-2 text-[17px] text-ink-2 max-w-[62ch]">
        <li>– Problems come from skills you&apos;ve covered, at interview level.</li>
        <li>– No hints, no coach, no solutions. You can run the visible tests and submit as often as you like.</li>
        <li>– Your last submission for each problem counts. Results update your map and your &ldquo;solved alone&rdquo; number.</li>
      </ul>
      <div className="mt-8">
        {judge === "off" ? <JudgeNotice judge={judge} /> : <StartInterviewButton />}
      </div>
      <div className="mt-10 grid sm:grid-cols-2 gap-4">
        <Link href="/questions" className="sheet p-5 block lift">
          <span className="kicker">Warm up</span>
          <p className="display text-[21px] mt-1">Spoken questions</p>
          <p className="text-[15px] text-ink-2 mt-1">The theory questions, including the twisted wordings.</p>
        </Link>
        <Link href="/drills/ai-code" className="sheet p-5 block lift">
          <span className="kicker">Warm up</span>
          <p className="display text-[21px] mt-1">Review AI code</p>
          <p className="text-[15px] text-ink-2 mt-1">Spot the bug in code that looks right.</p>
        </Link>
      </div>
      {past.length > 0 && (
        <section className="mt-14">
          <h2 className="display text-[24px] border-b-[1.5px] border-ink pb-2">Past rounds</h2>
          <ul>
            {past.map((p) => (
              <li key={p.id} className="flex items-center justify-between py-3 border-b border-dashed border-rule text-[16px]">
                <span className="font-mono text-[14px] text-ink-3">
                  {new Date(p.startedAt).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Kolkata" })}
                </span>
                <span>{p.finished ? `${p.passed} / ${p.total} solved` : "not finished"}</span>
                <Link href={`/interview/${p.id}`} className="link-quiet text-[14px]">
                  {p.finished ? "See report" : "Go back in"}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

export default async function InterviewLobby() {
  return inLang(() => InterviewLobbyBody());
}
