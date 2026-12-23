import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { requirePageUser } from "@/server/page-auth";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { getMistakeNotebook } from "@/server/mistakes";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";
import { getStreakView } from "@/server/habit/daily";
import { focusTrack } from "@/server/tracks";

interface Room {
  href: string;
  title: string;
  note: string;
  /** Something waiting right now, e.g. "3 due" */
  badge?: string;
}

async function PracticePageBody() {
  const user = await requirePageUser();
  const [dueSkills, dueCards, notebook, streak, focus] = await Promise.all([
    store.dueReviewSkills(user.id),
    rs.dueCardIds(user.id),
    getMistakeNotebook(user.id),
    getStreakView(user.id),
    focusTrack(user.id),
  ]);

  const { T, F } = pageT();
  const rooms: Room[] = [
    {
      href: "/review",
      title: T("pr.review"),
      note: T("pr.reviewNote"),
      badge: dueSkills.length ? F("pr.due", { n: dueSkills.length }) : undefined,
    },
    {
      href: "/questions",
      title: T("rm.interviewQs"),
      note: T("pr.cardsNote"),
      badge: dueCards.length ? F("pr.due", { n: dueCards.length }) : undefined,
    },
    {
      href: "/drills/ai-code",
      title: T("rm.reviewAi"),
      note: T("pr.aiNote"),
    },
    {
      href: "/mistakes",
      title: T("pr.mistakes"),
      note: T("pr.mistakesNote"),
      badge: notebook.entries.length ? F("pr.kinds", { n: notebook.entries.length }) : undefined,
    },
    {
      href: "/interview",
      title: T("pr.room"),
      note: T("pr.roomNote"),
    },
    {
      href: "/map",
      title: T("pr.lessons"),
      note: T("pr.lessonsNote"),
    },
    { href: "/daily", title: T("daily.kicker"), note: T("pr.dailyNote"), badge: streak.current > 0 ? F("streak.days", { n: streak.current }) : undefined },
    { href: `/quiz?track=${focus}&scope=mixed&count=10`, title: T("quiz.scope.mixed"), note: T("pr.mixedNote") },
    { href: "/assess", title: T("pr.tests"), note: T("pr.testsNote") },
    { href: "/certificate", title: T("cert.kicker"), note: T("pr.certNote") },
    { href: "/visualise", title: T("vis.kicker"), note: T("pr.visNote") },
    { href: "/glossary", title: T("glossary.kicker"), note: T("pr.glossaryNote") },
    { href: `/cards?track=${focus}`, title: T("cards.kicker"), note: T("pr.cardsExportNote") },
  ];

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{T("nav.practice")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("pr.title")} <em>{T("pr.titleEm")}</em>
      </h1>
      <PageIntro page="practice" start={{ href: "/review", label: "intro.practice.startReview" }} className="mt-5" />
      <ul className="mt-8 grid sm:grid-cols-2 gap-4 stagger">
        {rooms.map((r) => (
          <li key={r.href}>
            <Link href={r.href} className="sheet p-5 h-full flex flex-col gap-2 lift">
              <span className="flex items-baseline justify-between gap-3">
                <span className="display text-[24px]">{r.title}</span>
                {r.badge && <span className="tag">{r.badge}</span>}
              </span>
              <span className="text-[15.5px] text-ink-2">{r.note}</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default async function PracticePage() {
  return inLang(() => PracticePageBody());
}
