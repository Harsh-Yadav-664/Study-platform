import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ItemRunner } from "@/components/ItemRunner";
import { requireEnrolledUser } from "@/server/page-auth";
import { getMistakePractice } from "@/server/mistakes";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function MistakePracticePageBody({
  params,
  searchParams,
}: {
  params: Promise<{ tag: string }>;
  searchParams: Promise<{ n?: string | string[] }>;
}) {
  const [{ tag }, sp] = await Promise.all([params, searchParams]);
  if (!/^[a-z0-9-]{1,40}$/.test(tag)) notFound();
  const { user } = await requireEnrolledUser();
  const raw = typeof sp.n === "string" ? Number.parseInt(sp.n, 10) : NaN;
  const v = await getMistakePractice(user.id, tag, Number.isFinite(raw) ? raw : undefined);
  if (!v) notFound();
  const { T, F } = pageT();
  return (
    <div className="mx-auto max-w-[900px] px-5 md:px-8 py-10">
      <Link href="/mistakes" className="link-quiet text-[14.5px]">
        ← {T("ms.notebook")}
      </Link>
      <p className="kicker mt-6">{T("mt.fixHabit")}</p>
      <h1 className="display text-[32px] md:text-[38px] mt-2">{v.label}</h1>
      <PageIntro page="mistakeTag" className="mt-5" />
      {v.why && <p className="mt-3 text-[16px] text-ink-2 max-w-[62ch]">{v.why}</p>}
      {v.item ? (
        <div className="mt-8">
          <ItemRunner key={v.item.id} item={v.item} context="lesson" />
          {v.count > 1 && (
            <p className="mt-8 text-[14.5px] text-ink-3">
              {F("mt.exOf", { i: v.index + 1, n: v.count })}{" "}
              <Link href={`/mistakes/${v.tag}?n=${v.index + 1}`} className="link-quiet">
                {T("mt.another")} →
              </Link>
            </p>
          )}
        </div>
      ) : (
        <p className="mt-8 text-ink-2">
          {T("mt.noExercise")}{" "}
          {v.skill ? (
            <Link href={`/learn/${v.skill.id}`} className="link-quiet">
              {F("mt.lessonCovers", { title: v.skill.title })}
            </Link>
          ) : null}
        </p>
      )}
    </div>
  );
}

export default async function MistakePracticePage(props: Parameters<typeof MistakePracticePageBody>[0]) {
  return inLang(() => MistakePracticePageBody(props));
}
