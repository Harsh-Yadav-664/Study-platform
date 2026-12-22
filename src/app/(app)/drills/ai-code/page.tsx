import { PageIntro } from "@/components/PageIntro";
import { AiReviewRunner } from "@/components/roadmap/AiReviewRunner";
import { requirePageUser } from "@/server/page-auth";
import { getAiReviewDrill } from "@/server/roadmap";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function AiCodeDrillPageBody() {
  const user = await requirePageUser();
  const v = await getAiReviewDrill(user.id);
  const { T, F } = pageT();
  return (
    <div className="mx-auto max-w-[860px] px-5 md:px-8 py-10">
      <p className="kicker">{T("rm.reviewAi")}</p>
      <h1 className="display text-[36px] md:text-[42px] mt-2">
        {T("ai.title")} <em>{T("ai.titleEm")}</em>
      </h1>
      <p className="mt-3 text-[16px] text-ink-2 max-w-[60ch]">
        {F("ai.intro", { n: v.checks.length, total: v.total })}
      </p>
      <PageIntro page="aiCode" className="mt-5" />
      <div className="mt-8">
        <AiReviewRunner checks={v.checks} seed={v.seed} />
      </div>
    </div>
  );
}

export default async function AiCodeDrillPage() {
  return inLang(() => AiCodeDrillPageBody());
}
