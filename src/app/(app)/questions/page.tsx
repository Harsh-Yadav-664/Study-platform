import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { CardDrill } from "@/components/roadmap/CardDrill";
import { requirePageUser } from "@/server/page-auth";
import { getCardDrill } from "@/server/roadmap";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function QuestionsPageBody() {
  const user = await requirePageUser();
  const v = await getCardDrill(user.id);
  const { T, F } = pageT();
  return (
    <div className="mx-auto max-w-[820px] px-5 md:px-8 py-10">
      <p className="kicker">{T("rm.interviewQs")}</p>
      <h1 className="display text-[36px] md:text-[42px] mt-2">
        {T("qs.title")} <em>{T("qs.titleEm")}</em>
      </h1>
      <p className="mt-3 text-[16px] text-ink-2 max-w-[60ch]">
        {T("qs.intro")}
      </p>
      <PageIntro page="questions" className="mt-5" />
      <p className="mt-2 font-mono text-[13px] text-ink-3">
        {F("qs.counts", { due: v.dueCount, fresh: v.newCount })}
      </p>
      <div className="mt-8">
        {v.cards.length ? (
          <CardDrill cards={v.cards} />
        ) : (
          <div className="dashed p-6">
            <p className="display text-[24px]">{T("qs.nothing")}</p>
            <p className="mt-2 text-[15.5px] text-ink-2">{T("qs.nothingNote")}</p>
            <Link href="/roadmap" className="btn btn-sm mt-4">
              {T("qs.openRoadmap")}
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
