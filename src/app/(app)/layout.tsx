import Link from "next/link";
import { AppNav } from "@/components/AppNav";
import { Logo } from "@/components/Logo";
import { requirePageUser } from "@/server/page-auth";
import { getShellView } from "@/server/views";

export const dynamic = "force-dynamic";

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const user = await requirePageUser();
  const shell = await getShellView(user);
  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-20 bg-paper border-b-[1.5px] border-ink">
        <div className="mx-auto max-w-[1360px] px-5 md:px-8 flex items-center gap-8 h-16">
          <Logo href="/today" />
          <div className="hidden md:block flex-1 min-w-0">
            <AppNav dueCount={shell.dueCount} />
          </div>
          <div className="ml-auto flex items-center gap-4">
            <Link href="/tracks" className="hidden lg:inline text-[13px] text-ink-3 hover:text-ink transition-colors" title="Your focus track. Switch it here.">
              {shell.focusTrackTitle}
            </Link>
            <Link href="/proof" className="hidden sm:flex items-baseline gap-2 font-mono text-[12px] tracking-wide" title="First tries on solo questions, with no hints">
              SOLVED ALONE <b className="font-display text-[20px]">{shell.solvedAlone}</b>
              <span className="text-ink-3">/ {shell.soloAttempted}</span>
            </Link>
            <Link href="/settings" className="text-[13px] link-quiet">
              {shell.isGuest ? "Save progress" : "Settings"}
            </Link>
          </div>
        </div>
        <div className="md:hidden px-5 border-t border-rule">
          <AppNav dueCount={shell.dueCount} />
        </div>
      </header>
      <main className="flex-1">{children}</main>
    </div>
  );
}
