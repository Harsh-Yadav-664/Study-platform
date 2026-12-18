import Link from "next/link";
import { Logo } from "@/components/Logo";

export default function NotFound() {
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
          This page <em>isn&apos;t here.</em>
        </h1>
        <p className="mt-5 text-[18px] text-ink-2">The link may be old, or a letter is off. Pick up from one of these.</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/" className="btn">
            Go home
          </Link>
          <Link href="/syllabus" className="btn btn-paper">
            See the roadmap
          </Link>
        </div>
      </main>
    </div>
  );
}
