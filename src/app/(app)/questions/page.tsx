import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { CardDrill } from "@/components/roadmap/CardDrill";
import { requirePageUser } from "@/server/page-auth";
import { getCardDrill } from "@/server/roadmap";
import { inLang } from "@/lib/i18n/server";

async function QuestionsPageBody() {
  const user = await requirePageUser();
  const v = await getCardDrill(user.id);
  return (
    <div className="mx-auto max-w-[820px] px-5 md:px-8 py-10">
      <p className="kicker">Interview questions</p>
      <h1 className="display text-[36px] md:text-[42px] mt-2">
        Asked straight, <em>then asked sideways.</em>
      </h1>
      <p className="mt-3 text-[16px] text-ink-2 max-w-[60ch]">
        Questions from topics you&apos;ve opened. Each time one comes back it may be worded differently, because interviewers
        rephrase. Your rating sets when you see it next, and never later than your plan&apos;s last day.
      </p>
      <PageIntro page="questions" className="mt-5" />
      <p className="mt-2 font-mono text-[13px] text-ink-3">
        {v.dueCount} due · {v.newCount} new
      </p>
      <div className="mt-8">
        {v.cards.length ? (
          <CardDrill cards={v.cards} />
        ) : (
          <div className="dashed p-6">
            <p className="display text-[24px]">Nothing to drill yet.</p>
            <p className="mt-2 text-[15.5px] text-ink-2">Open a topic on the roadmap. Its questions join this list.</p>
            <Link href="/roadmap" className="btn btn-sm mt-4">
              Open the roadmap
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}

export default async function QuestionsPage() {
  return inLang(() => QuestionsPageBody());
}
