import { PageIntro } from "@/components/PageIntro";
import { ProfilePanels } from "@/components/profile/ProfilePanels";
import { t } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";
import { loadProfile } from "@/server/profile/panels";

export const dynamic = "force-dynamic";

async function ProfilePageBody() {
  const user = await requirePageUser();
  const lang = await getLang();
  const panels = await loadProfile(user, lang);

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "profile.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "profile.heading")} <em>{t(lang, "profile.headingEm")}</em>
      </h1>
      <PageIntro page="profile" start={{ href: "/roadmap", label: "profile.start" }} className="mt-5" />
      <div className="mt-8">
        <ProfilePanels panels={panels} lang={lang} />
      </div>
    </div>
  );
}

export default async function ProfilePage() {
  return inLang(() => ProfilePageBody());
}
