import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { JudgeNotice } from "@/components/bits";
import { StartInterviewButton } from "@/components/InterviewRoom";
import { judgeMode } from "@/server/judge";
import { requireEnrolledUser } from "@/server/page-auth";
import { getInterviewList } from "@/server/views";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function InterviewLobbyBody() {
  const { user } = await requireEnrolledUser("/interview");
  const past = await getInterviewList(user.id);
  const judge = judgeMode();
  const { lang, T, F } = pageT();
  return (
    <div className="mx-auto max-w-[900px] px-5 md:px-12 py-10">
      <p className="kicker">{T("pr.room")}</p>
      <h1 className="display text-[40px] md:text-[48px] mt-2">
        {T("ivl.title")} <em>{T("ivl.noHelp")}</em>
      </h1>
      <PageIntro page="interview" className="mt-5" />
      <ul className="mt-6 space-y-2 text-[17px] text-ink-2 max-w-[62ch]">
        <li>– {T("ivl.rule1")}</li>
        <li>– {T("ivl.rule2")}</li>
        <li>– {T("ivl.rule3")}</li>
      </ul>
      <div className="mt-8">
        {judge === "off" ? <JudgeNotice judge={judge} lang={lang} /> : <StartInterviewButton />}
      </div>
      <div className="mt-10 grid sm:grid-cols-2 gap-4">
        <Link href="/questions" className="sheet p-5 block lift">
          <span className="kicker">{T("ivl.warm")}</span>
          <p className="display text-[21px] mt-1">{T("ivl.spoken")}</p>
          <p className="text-[15px] text-ink-2 mt-1">{T("ivl.spokenNote")}</p>
        </Link>
        <Link href="/drills/ai-code" className="sheet p-5 block lift">
          <span className="kicker">{T("ivl.warm")}</span>
          <p className="display text-[21px] mt-1">{T("rm.reviewAi")}</p>
          <p className="text-[15px] text-ink-2 mt-1">{T("ivl.aiNote")}</p>
        </Link>
      </div>
      {past.length > 0 && (
        <section className="mt-14">
          <h2 className="display text-[24px] border-b-[1.5px] border-ink pb-2">{T("ivl.past")}</h2>
          <ul>
            {past.map((p) => (
              <li key={p.id} className="flex items-center justify-between py-3 border-b border-dashed border-rule text-[16px]">
                <span className="font-mono text-[14px] text-ink-3">
                  {new Date(p.startedAt).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Kolkata" })}
                </span>
                <span>{p.finished ? F("ivl.solved", { passed: p.passed, total: p.total }) : T("ivl.notFinished")}</span>
                <Link href={`/interview/${p.id}`} className="link-quiet text-[14px]">
                  {p.finished ? T("ivl.report") : T("ivl.goBack")}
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
