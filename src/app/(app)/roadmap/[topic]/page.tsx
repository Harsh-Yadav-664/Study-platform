import { notFound } from "next/navigation";
import { TopicPlayer } from "@/components/roadmap/TopicPlayer";
import { requirePageUser } from "@/server/page-auth";
import { getTopicView } from "@/server/roadmap";
import { inLang } from "@/lib/i18n/server";

async function TopicPageBody({ params }: { params: Promise<{ topic: string }> }) {
  const { topic } = await params;
  const user = await requirePageUser();
  const view = await getTopicView(user.id, topic);
  if (!view) notFound();
  return <TopicPlayer key={view.id} t={view} />;
}

export default async function TopicPage(props: Parameters<typeof TopicPageBody>[0]) {
  return inLang(() => TopicPageBody(props));
}
