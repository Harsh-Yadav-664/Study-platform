import { notFound } from "next/navigation";
import { LessonPlayer } from "@/components/LessonPlayer";
import { requireEnrolledUser } from "@/server/page-auth";
import { getLessonView } from "@/server/views";

export default async function LearnPage({
  params,
  searchParams,
}: {
  params: Promise<{ skill: string }>;
  searchParams: Promise<{ route?: string | string[] }>;
}) {
  const [{ skill }, sp] = await Promise.all([params, searchParams]);
  const { user } = await requireEnrolledUser();
  const view = await getLessonView(user.id, skill, sp.route === "deep" ? "deep" : "quick");
  if (!view) notFound();
  return <LessonPlayer key={view.route} view={view} />;
}
