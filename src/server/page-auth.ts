import { redirect } from "next/navigation";
import { getServerSession } from "@/server/auth";
import { getEnrollment } from "@/server/learner/store";

export async function requirePageUser() {
  const session = await getServerSession();
  if (!session) redirect("/start");
  return session.user as typeof session.user & { isAnonymous?: boolean | null };
}

export async function requireEnrolledUser() {
  const user = await requirePageUser();
  const enrollment = await getEnrollment(user.id);
  if (!enrollment) redirect("/start");
  return { user, enrollment };
}
