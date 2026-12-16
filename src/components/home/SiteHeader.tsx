import Link from "next/link";
import { Logo } from "@/components/Logo";

/** Header for public pages (home, syllabus). Signed-in learners get "Open my day". */
export function SiteHeader({ signedIn }: { signedIn: boolean }) {
  return (
    <header className="sticky top-0 z-30 border-b-[1.5px] border-ink bg-paper/95 backdrop-blur-sm">
      <div className="mx-auto max-w-[1200px] px-5 md:px-8 h-16 flex items-center gap-6">
        <Logo />
        <nav className="hidden md:flex items-center gap-6 text-[15px] text-ink-2" aria-label="Site">
          <Link href="/#f-roadmap" className="hover:text-ink">
            Roadmap
          </Link>
          <Link href="/#f-time" className="hover:text-ink">
            Plans
          </Link>
          <Link href="/#f-hints" className="hover:text-ink">
            How you learn
          </Link>
          <Link href="/syllabus" className="hover:text-ink">
            Syllabus
          </Link>
          <Link href="/#faq" className="hover:text-ink">
            Questions
          </Link>
        </nav>
        <div className="ml-auto flex items-center gap-5 text-[15px]">
          {!signedIn && (
            <Link href="/login" className="link-quiet">
              Sign in
            </Link>
          )}
          <Link href={signedIn ? "/today" : "/start"} className="btn btn-sm">
            {signedIn ? "Open my day" : "Start free"}
          </Link>
        </div>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="border-t-[1.5px] border-ink bg-paper">
      <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-8 flex flex-wrap items-center gap-x-6 gap-y-3 text-[14px] text-ink-3">
        <span className="font-display text-[18px] text-ink">
          Logic<span className="italic text-red">forge</span>
        </span>
        <Link href="/syllabus" className="link-quiet">
          Python syllabus
        </Link>
        <Link href="/syllabus?track=ai-ml" className="link-quiet">
          AI and ML syllabus
        </Link>
        <Link href="/start" className="link-quiet">
          Start the check
        </Link>
        <Link href="/login" className="link-quiet">
          Sign in
        </Link>
      </div>
    </footer>
  );
}
