import Link from "next/link";
import { t, tf, type DictKey, type Lang } from "@/lib/i18n";
import type { CertBand, ExamReport, SectionKey } from "@/server/exams/engine";

export const SECTION_LABEL: Record<SectionKey, DictKey> = {
  concepts: "exam.section.concepts",
  output: "exam.section.output",
  review: "exam.section.review",
  coding: "exam.section.coding",
  mixed: "exam.section.mixed",
};

export const KIND_LABEL: Record<string, DictKey> = {
  "oa-campus": "assess.campus.title",
  "oa-product": "assess.product.title",
  cert: "cert.examTitle",
};

export const BAND_LABEL: Record<CertBand, DictKey> = {
  distinction: "cert.band.distinction",
  merit: "cert.band.merit",
  pass: "cert.band.pass",
};

/** The end-of-test report: score, each section, and the areas that lost the most marks. */
export function ExamReportView({ r, lang }: { r: ExamReport; lang: Lang }) {
  const tone = r.pct >= 80 ? "text-moss" : r.pct >= 60 ? "text-mustard" : "text-red";
  const weak = r.areas.filter((a) => a.right < a.total).slice(0, 6);
  return (
    <section className="sheet p-6 md:p-8" aria-live="polite">
      <span className={`stamp text-[18px] ${tone}`}>{tf(lang, "exam.report.score", { right: r.right, total: r.total, pct: r.pct })}</span>
      <p className="mt-4 text-[15.5px] text-ink-2">{tf(lang, "exam.report.time", { n: r.minutesUsed })}</p>

      <h2 className="kicker mt-7">{t(lang, "exam.report.sections")}</h2>
      <table className="mt-3 w-full text-[15px]">
        <tbody>
          {r.sections.map((s) => (
            <tr key={s.key} className="border-b border-rule">
              <td className="py-2 pr-3">{t(lang, SECTION_LABEL[s.key])}</td>
              <td className="py-2 pr-3 font-mono">
                {s.right}/{s.total}
              </td>
              <td className="py-2 text-ink-3 text-[14px]">
                {tf(lang, "exam.report.answered", { n: s.answered })}
                {s.ungraded > 0 ? ` · ${tf(lang, "exam.report.ungraded", { n: s.ungraded })}` : ""}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2 className="kicker mt-7">{t(lang, "exam.report.weak")}</h2>
      {weak.length > 0 ? (
        <ul className="mt-3 grid sm:grid-cols-2 gap-2.5">
          {weak.map((a) => (
            <li key={a.key}>
              <Link href={a.href} className="sheet-soft lift flex items-center justify-between gap-3 px-3.5 py-2.5 text-[15px]">
                <span>{a.title}</span>
                <span className="font-mono text-[13.5px] text-ink-3">
                  {a.right}/{a.total}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, "exam.report.noWeak")}</p>
      )}
    </section>
  );
}
