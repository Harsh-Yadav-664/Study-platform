import { DrillPlayer } from "@/components/DrillPlayer";
import { requireEnrolledUser } from "@/server/page-auth";
import { getReviewView } from "@/server/views";

export default async function ReviewPage() {
  const { user } = await requireEnrolledUser();
  return <DrillPlayer view={await getReviewView(user.id)} />;
}
