import Link from "next/link";
import { roadmapTracks } from "@/content/roadmap";
import { getTrack, isTrackId } from "@/content/tracks";
import { StartExamButton } from "@/components/exam/ExamButtons";
import { KIND_LABEL, SECTION_LABEL } from "@/components/exam/ExamReportView";
import { PageIntro } from "@/components/PageIntro";
import { t, tf, type DictKey } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { BLUEPRINTS, listExams, totalMinutes } from "@/server/exams";
import type { ExamReport } from "@/server/exams/engine";
import { requirePageUser } from "@/server/page-auth";
import { focusTrack } from "@/server/tracks";

const STYLES = [
  { kind: "oa-campus", title: "assess.campus.title", note: "assess.campus.note" },
  { kind: "oa-product", title: "assess.product.title", note: "assess.product.note" },
] as const satisfies readonly { kind: "oa-campus" | "oa-product"; title: DictKey; note: DictKey }[];

async function AssessBody({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const user = await requirePageUser();
  const sp = await searchParams;
  const [lang, focus, past] = await Promise.all([getLang(), focusTrack(user.id), listExams(user.id, 12)]);
  const tracks = roadmapTracks();
  const asked = Array.isArray(sp.track) ? sp.track[0] : sp.track;
  const track = isTrackId(asked) && tracks.includes(asked) ? asked : tracks.includes(focus) ? focus : tracks[0];
  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "assess.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "assess.heading")} <em>{t(lang, "assess.headingEm")}</em>
      </h1>
      <PageIntro page="assess" className="mt-5" />

      <div className="mt-7 flex flex-wrap items-center gap-2" role="group" aria-label={t(lang, "assess.subject")}>
        <span className="kicker mr-2">{t(lang, "assess.subject")}</span>
        {tracks.map((id) => (
          <Link
            key={id}
            href={`/assess?track=${id}`}
            className={`px-3 py-1.5 border-[1.5px] text-[14.5px] ${id === track ? "border-red text-red font-semibold" : "border-rule"}`}
            aria-current={id === track ? "true" : undefined}
          >
            {getTrack(id).title}
          </Link>
        ))}
      </div>

      <div className="mt-6 grid md:grid-cols-2 gap-5">
        {STYLES.map((s) => {
          const bp = BLUEPRINTS[s.kind];
          return (
            <section key={s.kind} className="sheet p-6">
              <h2 className="display text-[26px]">{t(lang, s.title)}</h2>
              <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, s.note)}</p>
              <ul className="mt-4 space-y-1.5 text-[15px]">
                {bp.sections.map((sec) => (
                  <li key={sec.key} className="flex justify-between gap-3 border-b border-rule pb-1.5">
                    <span>{t(lang, SECTION_LABEL[sec.key])}</span>
                    <span className="font-mono text-[13.5px] text-ink-3">
                      {tf(lang, "assess.qMin", { n: sec.count, m: sec.minutes })}
                    </span>
                  </li>
                ))}
              </ul>
              <p className="mt-3 font-mono text-[13.5px]">{tf(lang, "assess.total", { m: totalMinutes(bp) })}</p>
              <div className="mt-5">
                <StartExamButton kind={s.kind} track={track} label={t(lang, "assess.start")} />
              </div>
            </section>
          );
        })}
      </div>
      <p className="mt-4 text-[14.5px] text-ink-3">{t(lang, "assess.disclaimer")}</p>

      <h2 className="kicker mt-10">{t(lang, "assess.past")}</h2>
      {past.length === 0 ? (
        <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, "assess.pastNone")}</p>
      ) : (
        <ul className="mt-3 space-y-2">
          {past.map((e) => {
            const r = e.report as unknown as ExamReport | null;
            return (
              <li key={e.id}>
                <Link href={`/assess/${e.id}`} className="sheet-soft lift flex flex-wrap items-center justify-between gap-3 px-4 py-3 text-[15px]">
                  <span>
                    {t(lang, KIND_LABEL[e.kind] ?? "assess.campus.title")} · {isTrackId(e.track) ? getTrack(e.track).title : e.track}
                  </span>
                  <span className="font-mono text-[13.5px] text-ink-3">
                    {e.finishedAt ? (r ? `${r.pct}%` : "—") : t(lang, "assess.inProgress")} ·{" "}
                    {e.startedAt.toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", { day: "numeric", month: "short", timeZone: "Asia/Kolkata" })}
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export default async function AssessPage(props: Parameters<typeof AssessBody>[0]) {
  return inLang(() => AssessBody(props));
}
