import Link from "next/link";
import { notFound } from "next/navigation";
import { EndExamButton, StartSectionButton } from "@/components/exam/ExamButtons";
import { BAND_LABEL, ExamReportView, KIND_LABEL, SECTION_LABEL } from "@/components/exam/ExamReportView";
import { ExamRunner } from "@/components/exam/ExamRunner";
import { JudgeNotice } from "@/components/bits";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { getExamView, issueCertificate } from "@/server/exams";
import { requirePageUser } from "@/server/page-auth";

async function ExamBody({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!/^[0-9a-f-]{36}$/.test(id)) notFound();
  const user = await requirePageUser();
  const [lang, first] = await Promise.all([getLang(), getExamView(user.id, id)]);
  if (!first) notFound();
  let v = first;
  // A test that ran out of time while away is scored on the server; issue its certificate too.
  if (v.finished && v.kind === "cert" && v.report?.passed && !v.certificateId) {
    await issueCertificate(user, v.id);
    v = (await getExamView(user.id, id)) ?? v;
  }
  const title = `${t(lang, KIND_LABEL[v.kind])} · ${v.trackTitle}`;
  const hasCoding = v.sections.some((s) => s.key === "coding");

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{title}</p>
      {v.finished && v.report ? (
        <>
          <h1 className="display text-[36px] md:text-[42px] mt-2">{t(lang, "exam.report.title")}</h1>
          {v.kind === "cert" && (
            <div className={`mt-5 sheet p-5 border-l-[3px] ${v.report.passed ? "border-l-moss" : "border-l-red"}`}>
              <p className="font-semibold text-[17px]">
                {v.report.passed ? tf(lang, "cert.passed", { band: t(lang, BAND_LABEL[v.report.band ?? "pass"]) }) : tf(lang, "cert.failed", { pct: 70 })}
              </p>
              {v.certificateId && (
                <Link href={`/verify/${v.certificateId}`} className="btn btn-sm mt-3">
                  {t(lang, "cert.view")} →
                </Link>
              )}
            </div>
          )}
          <div className="mt-5">
            <ExamReportView r={v.report} lang={lang} />
          </div>
          <div className="mt-6 flex flex-wrap gap-4">
            <Link href={v.kind === "cert" ? "/certificate" : `/assess?track=${v.track}`} className="btn btn-paper">
              {t(lang, "exam.back")}
            </Link>
            <Link href={`/quiz?track=${v.track}&scope=weak&count=10`} className="link-quiet self-center text-[15px]">
              {t(lang, "exam.practiseWeak")}
            </Link>
          </div>
        </>
      ) : v.open ? (
        <div className="mt-3">
          <ExamRunner
            examId={v.id}
            index={v.open.index}
            sectionTitle={tf(lang, "exam.sectionOf", {
              n: v.open.index + 1,
              total: v.sections.length,
              name: t(lang, SECTION_LABEL[v.sections[v.open.index].key]),
            })}
            questions={v.open.questions}
            endsAt={v.open.endsAt}
            serverNow={new Date().toISOString()}
          />
          <div className="mt-8">
            <EndExamButton id={v.id} />
          </div>
        </div>
      ) : (
        <section className="mt-5 sheet p-6 md:p-8 max-w-[760px]">
          <h1 className="display text-[30px]">
            {tf(lang, "exam.sectionOf", { n: v.current + 1, total: v.sections.length, name: t(lang, SECTION_LABEL[v.sections[v.current].key]) })}
          </h1>
          <p className="mt-3 font-mono text-[14px]">
            {tf(lang, "assess.qMin", { n: v.sections[v.current].count, m: v.sections[v.current].minutes })}
          </p>
          <ul className="mt-4 space-y-1.5 text-[15.5px] text-ink-2 list-disc pl-5">
            <li>{t(lang, "exam.rule.timer")}</li>
            <li>{t(lang, "exam.rule.noHelp")}</li>
            <li>{t(lang, "exam.rule.oneWay")}</li>
            {v.sections[v.current].key === "coding" && <li>{t(lang, "exam.rule.coding")}</li>}
          </ul>
          {hasCoding && v.sections[v.current].key === "coding" && (
            <div className="mt-4">
              <JudgeNotice judge={v.judge} lang={lang} />
            </div>
          )}
          <div className="mt-6">
            <StartSectionButton id={v.id} index={v.current} label={t(lang, "exam.startSection")} />
          </div>
          <div className="mt-6">
            <EndExamButton id={v.id} />
          </div>
        </section>
      )}
    </div>
  );
}

export default async function ExamPage(props: Parameters<typeof ExamBody>[0]) {
  return inLang(() => ExamBody(props));
}
