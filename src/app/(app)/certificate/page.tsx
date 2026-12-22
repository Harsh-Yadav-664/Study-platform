import Link from "next/link";
import { roadmapTracks } from "@/content/roadmap";
import { getTrack, isTrackId } from "@/content/tracks";
import { CopyLink, StartExamButton } from "@/components/exam/ExamButtons";
import { BAND_LABEL } from "@/components/exam/ExamReportView";
import { PageIntro } from "@/components/PageIntro";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { BLUEPRINTS, certGateFor, myCertificates } from "@/server/exams";
import type { CertBand } from "@/server/exams/engine";
import { siteOrigin } from "@/server/origin";
import { requirePageUser } from "@/server/page-auth";

async function CertificateBody() {
  const user = await requirePageUser();
  const isGuest = Boolean(user.isAnonymous);
  const [lang, certs, origin] = await Promise.all([getLang(), myCertificates(user.id), siteOrigin()]);
  const tracks = roadmapTracks();
  const gates = await Promise.all(tracks.map((id) => certGateFor(user.id, isGuest, id)));
  const bp = BLUEPRINTS.cert;
  const fmt = (d: Date) => d.toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "Asia/Kolkata" });

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "cert.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "cert.heading")} <em>{t(lang, "cert.headingEm")}</em>
      </h1>
      <PageIntro page="certificate" className="mt-5" />
      <p className="mt-5 sheet-soft border-l-[3px] border-l-mustard px-4 py-2.5 text-[15px] text-ink-2" role="note">
        {t(lang, "cert.notOfficial")}
      </p>
      <p className="mt-4 text-[15.5px] text-ink-2">
        {tf(lang, "cert.rules", { n: bp.sections[0].count, m: bp.sections[0].minutes, pass: bp.passPct ?? 70 })}
      </p>

      <div className="mt-6 grid md:grid-cols-2 gap-5">
        {tracks.map((id, i) => {
          const g = gates[i];
          return (
            <section key={id} className="sheet p-6">
              <h2 className="display text-[26px]">{getTrack(id).title}</h2>
              {g.reason === "ok" && (
                <>
                  <p className="mt-2 text-[15.5px] text-moss">{t(lang, "cert.open")}</p>
                  <div className="mt-4">
                    <StartExamButton kind="cert" track={id} label={t(lang, "cert.start")} />
                  </div>
                </>
              )}
              {g.reason === "guest" && (
                <>
                  <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, "cert.guest")}</p>
                  <Link href="/settings" className="btn btn-sm btn-paper mt-4">
                    {t(lang, "header.saveProgress")} →
                  </Link>
                </>
              )}
              {g.reason === "locked" && (
                <>
                  <p className="mt-2 text-[15.5px] text-ink-2">{tf(lang, "cert.locked", { done: g.done, needed: g.needed })}</p>
                  <div className="mt-3 h-2 bg-paper-2 border border-rule" aria-hidden>
                    <div className="h-full bg-red" style={{ width: `${Math.min(100, Math.round((100 * g.done) / Math.max(1, g.needed)))}%` }} />
                  </div>
                  <Link href={`/roadmap?track=${id}`} className="btn btn-sm btn-paper mt-4">
                    {t(lang, "nav.roadmap")} →
                  </Link>
                </>
              )}
              {g.reason === "cooldown" && g.nextAt && (
                <p className="mt-2 text-[15.5px] text-ink-2">{tf(lang, "cert.cooldown", { date: fmt(g.nextAt) })}</p>
              )}
            </section>
          );
        })}
      </div>

      <h2 className="kicker mt-10">{t(lang, "cert.mine")}</h2>
      {certs.length === 0 ? (
        <p className="mt-2 text-[15.5px] text-ink-2">{t(lang, "cert.mineNone")}</p>
      ) : (
        <ul className="mt-3 space-y-2.5">
          {certs.map((c) => {
            const url = `${origin}/verify/${c.id}`;
            return (
              <li key={c.id} className="sheet-soft p-4 flex flex-wrap items-center gap-3 justify-between">
                <span className="text-[15.5px]">
                  <b>{isTrackId(c.track) ? getTrack(c.track).title : c.track}</b> · {t(lang, BAND_LABEL[c.band as CertBand] ?? "cert.band.pass")} · {fmt(c.issuedAt)}
                </span>
                <span className="flex flex-wrap gap-2">
                  <Link href={`/verify/${c.id}`} className="btn btn-sm">
                    {t(lang, "cert.view")}
                  </Link>
                  <CopyLink url={url} label={t(lang, "cert.copyLink")} />
                </span>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export default async function CertificatePage() {
  return inLang(() => CertificateBody());
}
