import { redirect } from "next/navigation";
import { LanguageSwitch } from "@/components/LanguageSwitch";
import { Logo } from "@/components/Logo";
import { ThemeToggle } from "@/components/ThemeToggle";
import { getLang, inLang } from "@/lib/i18n/server";
import { StartFlow } from "@/components/StartFlow";
import { getServerSession } from "@/server/auth";
import { getEnrollment } from "@/server/learner/store";
import { publicPaths } from "@/server/views";

export const dynamic = "force-dynamic";

/** Where a new learner goes after setup. Only these pages are allowed, so the link can't send anyone elsewhere. */
const NEXT = [
  "/check", "/plan/job", "/plan", "/roadmap",
  "/today", "/review", "/progress", "/interview", "/proof", "/settings", "/mistakes", "/map",
  "/daily", "/assess", "/certificate", "/visualise", "/glossary", "/readiness", "/cards", "/practice", "/quiz",
] as const;
type Next = (typeof NEXT)[number];

async function StartPageBody({ searchParams }: { searchParams: Promise<{ next?: string }> }) {
  const { next: raw } = await searchParams;
  const next: Next = (NEXT as readonly string[]).includes(raw ?? "") ? (raw as Next) : "/check";
  const session = await getServerSession();
  const lang = await getLang();
  if (session && (await getEnrollment(session.user.id))) redirect(next === "/check" ? "/today" : next);
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1000px] px-5 md:px-8 h-16 flex items-center gap-3">
          <Logo />
          <span className="flex-1" />
          <LanguageSwitch lang={lang} />
          <ThemeToggle />
        </div>
      </header>
      <StartFlow paths={publicPaths()} hasSession={Boolean(session)} next={next} />
    </div>
  );
}

export default async function StartPage(props: Parameters<typeof StartPageBody>[0]) {
  return inLang(() => StartPageBody(props));
}
