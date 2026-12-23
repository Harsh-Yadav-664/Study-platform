import { PageIntro } from "@/components/PageIntro";
import { SettingsPanel } from "@/components/SettingsPanel";
import { isGoogleOAuthConfigured } from "@/server/auth";
import { requireEnrolledUser } from "@/server/page-auth";
import { publicPaths } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

async function SettingsPageBody() {
  const { user, enrollment } = await requireEnrolledUser("/settings");
  return (
    <>
      <div className="mx-auto max-w-[860px] px-5 md:px-8 pt-6">
        <PageIntro page="settings" />
      </div>
      <SettingsPanel
      isGuest={Boolean(user.isAnonymous)}
      email={user.isAnonymous ? null : user.email}
      google={isGoogleOAuthConfigured()}
      paths={publicPaths()}
      current={{
        pathId: enrollment.pathId,
        dailyMinutes: enrollment.dailyMinutes,
        targetDate: enrollment.targetDate ? enrollment.targetDate.toISOString().slice(0, 10) : "",
      }}
    />
    </>
  );
}

export default async function SettingsPage() {
  return inLang(() => SettingsPageBody());
}
