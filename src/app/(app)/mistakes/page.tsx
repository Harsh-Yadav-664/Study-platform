import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { CodeBlock } from "@/components/Markdown";
import { requireEnrolledUser } from "@/server/page-auth";
import { getMistakeNotebook } from "@/server/mistakes";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

function ago(iso: string, F: ReturnType<typeof pageT>["F"], T: ReturnType<typeof pageT>["T"]): string {
  const days = Math.floor((Date.now() - new Date(iso).getTime()) / 86_400_000);
  return days <= 0 ? T("ms.today") : days === 1 ? T("ms.yesterday") : F("ms.daysAgo", { n: days });
}

async function MistakesPageBody() {
  const { user } = await requireEnrolledUser("/mistakes");
  const v = await getMistakeNotebook(user.id);
  const { T, F } = pageT();
  return (
    <div className="mx-auto max-w-[900px] px-5 md:px-8 py-10">
      <p className="kicker">{T("ms.notebook")}</p>
      <h1 className="display text-[36px] md:text-[42px] mt-2">
        {T("ms.title")} <em>{T("ms.titleEm")}</em>
      </h1>
      <p className="mt-3 text-[16px] text-ink-2 max-w-[62ch]">
        {T("ms.intro")}
      </p>
      <PageIntro page="mistakes" className="mt-5" />

      {v.entries.length === 0 ? (
        <div className="mt-10 dashed p-6">
          <p className="text-[16px]">{T("ms.empty")}</p>
          <Link href="/today" className="btn mt-4">
            {T("lesson.backToday")}
          </Link>
        </div>
      ) : (
        <ol className="mt-10 space-y-6">
          {v.entries.map((e) => (
            <li key={e.tag} className="sheet p-5 md:p-6 enter">
              <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                <span className="font-mono text-[14px] text-red">{e.count}×</span>
                <h2 className="display text-[22px] flex-1 min-w-[12rem]">{e.label}</h2>
                <span className="font-mono text-[13px] text-ink-3">{F("ms.last", { when: ago(e.lastSeen, F, T) })}</span>
              </div>
              {e.why && <p className="mt-2 text-[16px] text-ink-2 max-w-[64ch]">{e.why}</p>}
              {e.example && (
                <details className="mt-4">
                  <summary className="text-[14.5px] text-ink-3 cursor-pointer">{T("ms.yourCode")}</summary>
                  <p className="mt-2 text-[14px] text-ink-3">{e.example.prompt}</p>
                  <CodeBlock code={e.example.code} className="mt-2 text-[14px]" />
                </details>
              )}
              <div className="mt-4 flex flex-wrap items-center gap-4">
                {e.canPractise && (
                  <Link href={`/mistakes/${e.tag}`} className="btn btn-sm">
                    {T("ms.fixIt")}
                  </Link>
                )}
                {e.skill && (
                  <Link href={`/learn/${e.skill.id}`} className="link-quiet text-[14.5px]">
                    {F("ms.lesson", { title: e.skill.title })}
                  </Link>
                )}
              </div>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}

export default async function MistakesPage() {
  return inLang(() => MistakesPageBody());
}
