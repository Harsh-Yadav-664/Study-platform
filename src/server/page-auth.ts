import { redirect } from "next/navigation";
import { getServerSession } from "@/server/auth";
import { getEnrollment } from "@/server/learner/store";

export async function requirePageUser() {
  const session = await getServerSession();
  if (!session) redirect("/start");
  return session.user as typeof session.user & { isAnonymous?: boolean | null };
}

/**
 * A signed-in learner with a goal. Without a goal they go to /start; `from` (this page's path)
 * brings them back here once they've picked one.
 */
export async function requireEnrolledUser(from?: string) {
  const user = await requirePageUser();
  const enrollment = await getEnrollment(user.id);
  if (!enrollment) redirect(from ? `/start?next=${encodeURIComponent(from)}` : "/start");
  return { user, enrollment };
}
