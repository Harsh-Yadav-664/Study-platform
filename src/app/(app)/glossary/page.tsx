import { GlossaryList } from "@/components/glossary/GlossaryList";
import { PageIntro } from "@/components/PageIntro";
import { GLOSSARY } from "@/content/glossary";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";

async function GlossaryBody() {
  await requirePageUser();
  const lang = await getLang();
  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "glossary.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "glossary.heading")} <em>{tf(lang, "glossary.headingEm", { n: GLOSSARY.length })}</em>
      </h1>
      <PageIntro page="glossary" className="mt-5" />
      <div className="mt-7">
        <GlossaryList rows={GLOSSARY} lang={lang} />
      </div>
    </div>
  );
}

export default async function GlossaryPage() {
  return inLang(() => GlossaryBody());
}
