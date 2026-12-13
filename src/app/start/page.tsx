import { redirect } from "next/navigation";
import { Logo } from "@/components/Logo";
import { StartFlow } from "@/components/StartFlow";
import { getServerSession } from "@/server/auth";
import { getEnrollment } from "@/server/learner/store";
import { PUBLIC_PATHS } from "@/server/views";

export const dynamic = "force-dynamic";

export default async function StartPage() {
  const session = await getServerSession();
  if (session && (await getEnrollment(session.user.id))) redirect("/today");
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1000px] px-5 md:px-8 h-16 flex items-center">
          <Logo />
        </div>
      </header>
      <StartFlow paths={PUBLIC_PATHS} hasSession={Boolean(session)} />
    </div>
  );
}
