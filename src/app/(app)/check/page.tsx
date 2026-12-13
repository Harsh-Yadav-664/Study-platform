import { PlacementFlow } from "@/components/PlacementFlow";
import { requireEnrolledUser } from "@/server/page-auth";
import { getPath } from "@/content/registry";

export default async function CheckPage() {
  const { enrollment } = await requireEnrolledUser();
  return <PlacementFlow pathTitle={getPath(enrollment.pathId)?.title ?? ""} />;
}
