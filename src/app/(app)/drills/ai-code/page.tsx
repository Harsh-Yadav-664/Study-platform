import { PageIntro } from "@/components/PageIntro";
import { AiReviewRunner } from "@/components/roadmap/AiReviewRunner";
import { requirePageUser } from "@/server/page-auth";
import { getAiReviewDrill } from "@/server/roadmap";
import { inLang } from "@/lib/i18n/server";

async function AiCodeDrillPageBody() {
  const user = await requirePageUser();
  const v = await getAiReviewDrill(user.id);
  return (
    <div className="mx-auto max-w-[860px] px-5 md:px-8 py-10">
      <p className="kicker">Review AI code</p>
      <h1 className="display text-[36px] md:text-[42px] mt-2">
        An AI wrote this. <em>Find what&apos;s wrong.</em>
      </h1>
      <p className="mt-3 text-[16px] text-ink-2 max-w-[60ch]">
        Code that runs, reads well and is still wrong: the mistakes coding assistants actually make. {v.checks.length} of{" "}
        {v.total}, mixed across topics, the ones you&apos;ve studied first.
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
