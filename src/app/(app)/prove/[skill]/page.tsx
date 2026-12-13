import { notFound } from "next/navigation";
import { DrillPlayer } from "@/components/DrillPlayer";
import { requireEnrolledUser } from "@/server/page-auth";
import { getProveView } from "@/server/views";

export default async function ProvePage({ params }: { params: Promise<{ skill: string }> }) {
  const { skill } = await params;
  const { user } = await requireEnrolledUser();
  const view = await getProveView(user.id, skill);
  if (!view) notFound();
  return <DrillPlayer view={view} />;
}
