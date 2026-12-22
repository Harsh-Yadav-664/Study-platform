import { PageIntro } from "@/components/PageIntro";
import { PlacementFlow } from "@/components/PlacementFlow";
import { requireEnrolledUser } from "@/server/page-auth";
import { getPath } from "@/content/registry";
import { inLang } from "@/lib/i18n/server";

async function CheckPageBody() {
  const { enrollment } = await requireEnrolledUser();
  return (
    <>
      <div className="mx-auto max-w-[860px] px-5 md:px-8 pt-6">
        <PageIntro page="check" start={{ href: "/roadmap", label: "intro.check.start" }} />
      </div>
      <PlacementFlow pathTitle={getPath(enrollment.pathId)?.title ?? ""} />
    </>
  );
}

export default async function CheckPage() {
  return inLang(() => CheckPageBody());
}
