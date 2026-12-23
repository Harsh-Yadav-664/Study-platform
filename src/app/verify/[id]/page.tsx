import type { Metadata } from "next";
import Link from "next/link";
import { BadgeCheck } from "lucide-react";
import { getTrack, isTrackId } from "@/content/tracks";
import { BAND_LABEL } from "@/components/exam/ExamReportView";
import { SiteHeader } from "@/components/home/SiteHeader";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { getServerSession } from "@/server/auth";
import { getCertificate } from "@/server/exams";
import type { CertBand } from "@/server/exams/engine";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Verify a LogicForge certificate",
  robots: { index: false, follow: false },
};

/**
 * Public check of a certificate link: the name on it, the subject, the band and the date.
 * Nothing else about the learner is shown (no email, no scores per question, no account details).
 */
async function VerifyBody({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const [lang, cert, session] = await Promise.all([getLang(), getCertificate(id), getServerSession()]);
  const date = (d: Date) =>
    d.toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "Asia/Kolkata" });
  return (
    <div className="min-h-screen flex flex-col">
      <SiteHeader signedIn={Boolean(session)} />
      <main className="flex-1 mx-auto w-full max-w-[820px] px-5 md:px-8 py-12">
        {cert ? (
          <article className="sheet p-7 md:p-10 text-center">
            <BadgeCheck size={44} strokeWidth={1.5} className="mx-auto text-moss" aria-hidden />
            <p className="kicker mt-4">{t(lang, "verify.kicker")}</p>
            <h1 className="display text-[34px] md:text-[44px] mt-3">{cert.name}</h1>
            <p className="mt-4 text-[17px]">
              {tf(lang, "verify.line", {
                track: isTrackId(cert.track) ? getTrack(cert.track).title : cert.track,
                band: t(lang, BAND_LABEL[cert.band as CertBand] ?? "cert.band.pass"),
              })}
            </p>
            <p className="mt-2 font-mono text-[14px] text-ink-3">
              {tf(lang, "verify.issued", { date: date(cert.issuedAt) })} · {tf(lang, "verify.id", { id: cert.id })}
            </p>
            <p className="mt-6 text-[14.5px] text-ink-2 max-w-[60ch] mx-auto">{t(lang, "cert.notOfficial")}</p>
            <p className="mt-2 text-[14px] text-ink-3 max-w-[60ch] mx-auto">{t(lang, "verify.how")}</p>
          </article>
        ) : (
          <div className="dashed p-7">
            <h1 className="display text-[28px]">{t(lang, "verify.notFound")}</h1>
            <p className="mt-3 text-[15.5px] text-ink-2">{t(lang, "verify.notFoundNote")}</p>
          </div>
        )}
        <p className="mt-8 text-center">
          <Link href="/" className="link-quiet text-[15px]">
            {t(lang, "verify.about")}
          </Link>
        </p>
      </main>
    </div>
  );
}

export default async function VerifyPage(props: Parameters<typeof VerifyBody>[0]) {
  return inLang(() => VerifyBody(props));
}
