import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { MapMeter } from "@/components/bits";
import { requireEnrolledUser } from "@/server/page-auth";
import { getTodayView } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

async function ProgressPageBody() {
  const { user } = await requireEnrolledUser("/progress");
  const v = (await getTodayView(user.id))!;

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">Progress · {v.pathTitle}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        What you know, <em>and the proof.</em>
      </h1>
      <PageIntro page="progress" className="mt-5" />
      <div className="mt-8 grid md:grid-cols-2 gap-4 stagger">
        <Link href="/map" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">Skill map</span>
          <MapMeter known={v.counts.known} shaky={v.counts.shaky} total={v.counts.total} />
          <span className="font-mono text-[13px] text-ink-3">
            {v.counts.known} proven · {v.counts.shaky} shaky · {v.counts.notLearned} to learn
          </span>
          <span className="text-[15.5px] text-ink-2">Every skill on your path, and which ones a solo check has proven.</span>
        </Link>
        <Link href="/proof" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">Proof</span>
          <span className="display text-[40px] leading-none">
            {v.solo.solvedAlone}
            <span className="text-[18px] text-ink-3 font-sans"> / {v.solo.attempted} first tries</span>
          </span>
          <span className="text-[15.5px] text-ink-2">Questions you solved alone, first try, no hints. The record you can show.</span>
        </Link>
        <Link href="/mistakes" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">Your mistakes</span>
          <span className="text-[15.5px] text-ink-2">
            The slips you repeat, like off-by-one slices or a mutable default, each with your own code and an exercise aimed at it.
          </span>
        </Link>
        <Link href="/tracks" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">Roadmap progress</span>
          <span className="text-[15.5px] text-ink-2">Topics done and skills proven in each subject: Python, AI and ML, DSA. Switch your focus here.</span>
        </Link>
      </div>
    </div>
  );
}

export default async function ProgressPage() {
  return inLang(() => ProgressPageBody());
}
