import { notFound } from "next/navigation";
import { InterviewRoom } from "@/components/InterviewRoom";
import { requireEnrolledUser } from "@/server/page-auth";
import { getInterviewView } from "@/server/views";

export default async function InterviewPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const { user } = await requireEnrolledUser();
  const view = await getInterviewView(user.id, id);
  if (!view) notFound();
  return <InterviewRoom view={view} />;
}
