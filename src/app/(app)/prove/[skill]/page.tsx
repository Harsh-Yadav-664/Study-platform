import { PageIntro } from "@/components/PageIntro";
import { notFound } from "next/navigation";
import { DrillPlayer } from "@/components/DrillPlayer";
import { requireEnrolledUser } from "@/server/page-auth";
import { getProveView } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

async function ProvePageBody({ params }: { params: Promise<{ skill: string }> }) {
  const { skill } = await params;
  const { user } = await requireEnrolledUser();
  const view = await getProveView(user.id, skill);
  if (!view) notFound();
  return (
    <>
      <div className="mx-auto max-w-[860px] px-5 md:px-8 pt-6">
        <PageIntro page="prove" />
      </div>
      <DrillPlayer view={view} />
    </>
  );
}

export default async function ProvePage(props: Parameters<typeof ProvePageBody>[0]) {
  return inLang(() => ProvePageBody(props));
}
