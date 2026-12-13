import { notFound } from "next/navigation";
import { LessonPlayer } from "@/components/LessonPlayer";
import { requireEnrolledUser } from "@/server/page-auth";
import { getLessonView } from "@/server/views";

export default async function LearnPage({ params }: { params: Promise<{ skill: string }> }) {
  const { skill } = await params;
  const { user } = await requireEnrolledUser();
  const view = await getLessonView(user.id, skill);
  if (!view) notFound();
  return <LessonPlayer view={view} />;
}
