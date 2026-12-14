import { notFound } from "next/navigation";
import { TopicPlayer } from "@/components/roadmap/TopicPlayer";
import { requirePageUser } from "@/server/page-auth";
import { getTopicView } from "@/server/roadmap";

export default async function TopicPage({ params }: { params: Promise<{ topic: string }> }) {
  const { topic } = await params;
  const user = await requirePageUser();
  const view = await getTopicView(user.id, topic);
  if (!view) notFound();
  return <TopicPlayer key={view.id} t={view} />;
}
