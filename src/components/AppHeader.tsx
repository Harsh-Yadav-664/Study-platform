import Link from "next/link";
import { UserRound } from "lucide-react";
import { AppNav } from "@/components/AppNav";
import { LanguageSwitch } from "@/components/LanguageSwitch";
import { Logo } from "@/components/Logo";
import { SearchBox } from "@/components/SearchBox";
import { ThemeToggle } from "@/components/ThemeToggle";
import { t } from "@/lib/i18n";
import { getLang } from "@/lib/i18n/server";
import { getShellView } from "@/server/views";

/** The signed-in app's header and menu. Also used on public pages (problems, topics) when someone is signed in. */
export async function AppHeader({
  user,
}: {
  user: { id: string; name: string; isAnonymous?: boolean | null };
}) {
  const [shell, lang] = await Promise.all([getShellView(user), getLang()]);
  return (
    <header className="sticky top-0 z-20 bg-paper border-b-[1.5px] border-ink">
      <div className="mx-auto max-w-[1360px] px-5 md:px-8 flex items-center gap-5 xl:gap-8 h-16">
        <Logo href="/today" />
        <div className="hidden lg:block flex-1 min-w-0">
          <AppNav dueCount={shell.dueCount} />
        </div>
        <div className="ml-auto flex items-center gap-3">
          <SearchBox />
          <Link
            href="/proof"
            className="hi-plain hidden xl:flex items-baseline gap-2 font-mono text-[13px] tracking-wide uppercase"
            title={t(lang, "header.solvedAloneTitle")}
          >
            {t(lang, "header.solvedAlone")}{" "}
            <b className="font-display text-[20px]">{shell.solvedAlone}</b>
            <span className="text-ink-3">/ {shell.soloAttempted}</span>
          </Link>
          <span className="hidden sm:inline-flex">
            <LanguageSwitch lang={lang} />
          </span>
          <ThemeToggle />
          <Link
            href="/profile"
            className="inline-grid place-items-center w-9 h-9 shrink-0 border-[1.5px] border-ink bg-paper-2 text-ink hover:bg-card hover:text-red transition-colors"
            aria-label={t(lang, "header.profile")}
            title={t(lang, "header.profile")}
          >
            <UserRound size={18} strokeWidth={1.75} aria-hidden />
          </Link>
          <Link
            href="/settings"
            className="hidden md:inline text-[14px] link-quiet"
          >
            {shell.isGuest
              ? t(lang, "header.saveProgress")
              : t(lang, "header.settings")}
          </Link>
        </div>
      </div>
      <div className="lg:hidden px-5 border-t border-rule flex items-center gap-4">
        <div className="flex-1 min-w-0">
          <AppNav dueCount={shell.dueCount} variant="scroll" />
        </div>
        <span className="sm:hidden shrink-0">
          <LanguageSwitch lang={lang} />
        </span>
      </div>
    </header>
  );
}
