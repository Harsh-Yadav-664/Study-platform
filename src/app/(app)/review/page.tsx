import { PageIntro } from "@/components/PageIntro";
import { DrillPlayer } from "@/components/DrillPlayer";
import { requireEnrolledUser } from "@/server/page-auth";
import { getReviewView } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

async function ReviewPageBody() {
  const { user } = await requireEnrolledUser("/review");
  return (
    <>
      <div className="mx-auto max-w-[860px] px-5 md:px-8 pt-6">
        <PageIntro page="review" />
      </div>
      <DrillPlayer view={await getReviewView(user.id)} />
    </>
  );
}

export default async function ReviewPage() {
  return inLang(() => ReviewPageBody());
}
