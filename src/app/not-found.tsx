import Link from "next/link";
import { Logo } from "@/components/Logo";
import { t } from "@/lib/i18n";
import { getLang } from "@/lib/i18n/server";

export default async function NotFound() {
  const lang = await getLang();
  const tr = (k: Parameters<typeof t>[1]) => t(lang, k);
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1000px] px-5 md:px-8 h-16 flex items-center">
          <Logo />
        </div>
      </header>
      <main className="mx-auto max-w-[620px] px-5 py-16 md:py-24">
        <p className="kicker">404</p>
        <h1 className="display text-[40px] md:text-[52px] mt-2">
          {tr("nf.page")} <em>{tr("nf.notHere")}</em>
        </h1>
        <p className="mt-5 text-[18px] text-ink-2">{tr("nf.note")}</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/" className="btn">
            {tr("err.home")}
          </Link>
          <Link href="/syllabus" className="btn btn-paper">
            {tr("err.roadmap")}
          </Link>
        </div>
      </main>
    </div>
  );
}
