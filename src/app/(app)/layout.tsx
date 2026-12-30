import { AppHeader } from "@/components/AppHeader";
import { inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";

export const dynamic = "force-dynamic";

async function AppLayoutBody({ children }: { children: React.ReactNode }) {
  const user = await requirePageUser();
  return (
    <div className="min-h-screen flex flex-col">
      <AppHeader user={user} />
      <main className="flex-1">{children}</main>
    </div>
  );
}

export default async function AppLayout(props: Parameters<typeof AppLayoutBody>[0]) {
  return inLang(() => AppLayoutBody(props));
}
