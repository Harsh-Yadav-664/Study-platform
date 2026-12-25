import Link from "next/link";
import { LanguageSwitch } from "@/components/LanguageSwitch";
import { Logo } from "@/components/Logo";
import { ThemeToggle } from "@/components/ThemeToggle";
import { t, tf } from "@/lib/i18n";
import { getTrack } from "@/content/tracks";
import { getLang } from "@/lib/i18n/server";

/** Header for public pages (home, syllabus). Signed-in learners get "Open my day". */
export async function SiteHeader({ signedIn }: { signedIn: boolean }) {
  const lang = await getLang();
  return (
    <header className="sticky top-0 z-30 border-b-[1.5px] border-ink bg-paper/95 backdrop-blur-sm">
      <div className="mx-auto max-w-[1200px] px-5 md:px-8 h-16 flex items-center gap-6">
        <Logo />
        <nav className="hidden md:flex items-center gap-6 text-[15px] text-ink-2" aria-label={t(lang, "site.nav")}>
          <Link href="/#subjects" className="hover:text-ink">
            {t(lang, "site.subjects")}
          </Link>
          <Link href="/problems" className="hover:text-ink">
            {t(lang, "nav.problems")}
          </Link>
          <Link href="/#f-hints" className="hover:text-ink">
            {t(lang, "site.howYouLearn")}
          </Link>
          <Link href="/syllabus" className="hover:text-ink">
            {t(lang, "site.syllabus")}
          </Link>
          <Link href="/#faq" className="hover:text-ink">
            {t(lang, "site.questions")}
          </Link>
        </nav>
        <div className="ml-auto flex items-center gap-3 sm:gap-5 text-[15px]">
          <span className="hidden sm:inline-flex">
            <LanguageSwitch lang={lang} />
          </span>
          <ThemeToggle />
          {!signedIn && (
            <Link href="/login" className="link-quiet">
              {t(lang, "site.signIn")}
            </Link>
          )}
          <Link href={signedIn ? "/today" : "/start"} className="btn btn-sm">
            {signedIn ? t(lang, "site.openMyDay") : t(lang, "site.startFree")}
          </Link>
        </div>
      </div>
    </header>
  );
}

export async function SiteFooter() {
  const lang = await getLang();
  return (
    <footer className="border-t-[1.5px] border-ink bg-paper">
      <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-8 flex flex-wrap items-center gap-x-6 gap-y-3 text-[14px] text-ink-3">
        <span className="font-display text-[18px] text-ink">
          Logic<span className="italic text-red">forge</span>
        </span>
        <Link href="/syllabus" className="link-quiet">
          {t(lang, "site.pythonSyllabus")}
        </Link>
        <Link href="/syllabus?track=ai-ml" className="link-quiet">
          {t(lang, "site.aimlSyllabus")}
        </Link>
        {(["dsa", "cpp", "java", "cp"] as const).map((id) => (
          <Link key={id} href={`/syllabus?track=${id}`} className="link-quiet">
            {tf(lang, "site.trackSyllabus", { track: getTrack(id).title })}
          </Link>
        ))}
        <Link href="/problems" className="link-quiet">
          {t(lang, "nav.problems")}
        </Link>
        <Link href="/start" className="link-quiet">
          {t(lang, "site.startCheck")}
        </Link>
        <Link href="/login" className="link-quiet">
          {t(lang, "site.signIn")}
        </Link>
        <span className="sm:ml-auto flex items-center gap-x-6">
          <Link href="/privacy" className="link-quiet">
            {t(lang, "site.privacy")}
          </Link>
          <Link href="/terms" className="link-quiet">
            {t(lang, "site.terms")}
          </Link>
          <LanguageSwitch lang={lang} className="sm:hidden" />
        </span>
      </div>
    </footer>
  );
}
