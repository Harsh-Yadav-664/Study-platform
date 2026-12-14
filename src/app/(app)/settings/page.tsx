import { SettingsPanel } from "@/components/SettingsPanel";
import { isGoogleOAuthConfigured } from "@/server/auth";
import { requireEnrolledUser } from "@/server/page-auth";
import { PUBLIC_PATHS } from "@/server/views";

export default async function SettingsPage() {
  const { user, enrollment } = await requireEnrolledUser();
  return (
    <SettingsPanel
      isGuest={Boolean(user.isAnonymous)}
      email={user.isAnonymous ? null : user.email}
      google={isGoogleOAuthConfigured()}
      paths={PUBLIC_PATHS}
      current={{
        pathId: enrollment.pathId,
        dailyMinutes: enrollment.dailyMinutes,
        targetDate: enrollment.targetDate ? enrollment.targetDate.toISOString().slice(0, 10) : "",
      }}
    />
  );
}
