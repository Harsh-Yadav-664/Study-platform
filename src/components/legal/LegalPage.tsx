import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { getLang } from "@/lib/i18n/server";

export interface LegalSection {
  title: string;
  body: string[];
}

/** Shared frame for the privacy and terms drafts: a clear draft banner, then plain sections. */
export async function LegalPage({
  signedIn,
  title,
  updated,
  intro,
  sections,
}: {
  signedIn: boolean;
  title: string;
  updated: string;
  intro: string;
  sections: LegalSection[];
}) {
  const lang = await getLang();
  return (
    <div className="min-h-screen">
      <SiteHeader signedIn={signedIn} />
      <main className="mx-auto max-w-[760px] px-5 md:px-8 py-12 md:py-16">
        <p className="border-[1.5px] border-red bg-red-soft px-4 py-3 font-semibold text-[16px]" role="note">
          Draft: needs a lawyer&apos;s review before launch. Placeholders in [brackets] must be filled in.
        </p>
        {lang === "hi" && (
          <p className="mt-4 border-l-4 border-ink pl-3 text-[16px] text-ink-2" lang="hi">
            यह page अभी सिर्फ़ English में है, क्योंकि legal शब्दों का गलत अनुवाद मतलब बदल सकता है। हिंदी version lawyer की जाँच के बाद आएगा।
          </p>
        )}
        <p className="kicker mt-8">Last updated {updated}</p>
        <h1 className="display text-[40px] md:text-[52px] mt-2">{title}</h1>
        <p className="mt-5 text-[18px] text-ink-2 leading-relaxed">{intro}</p>
        {sections.map((s) => (
          <section key={s.title} className="mt-10">
            <h2 className="display text-[26px] md:text-[30px]">{s.title}</h2>
            {s.body.map((para) => (
              <p key={para} className="mt-3 text-[17px] text-ink-2 leading-relaxed">
                {para}
              </p>
            ))}
          </section>
        ))}
      </main>
      <SiteFooter />
    </div>
  );
}
