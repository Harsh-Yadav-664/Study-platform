import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { requirePageUser } from "@/server/page-auth";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { getMistakeNotebook } from "@/server/mistakes";
import { inLang } from "@/lib/i18n/server";

interface Room {
  href: string;
  title: string;
  note: string;
  /** Something waiting right now, e.g. "3 due" */
  badge?: string;
}

async function PracticePageBody() {
  const user = await requirePageUser();
  const [dueSkills, dueCards, notebook] = await Promise.all([
    store.dueReviewSkills(user.id),
    rs.dueCardIds(user.id),
    getMistakeNotebook(user.id),
  ]);

  const rooms: Room[] = [
    {
      href: "/review",
      title: "Review",
      note: "Short, spaced checks on skills you've proven, right before you'd forget them.",
      badge: dueSkills.length ? `${dueSkills.length} due` : undefined,
    },
    {
      href: "/questions",
      title: "Interview questions",
      note: "Flashcards from the roadmap, asked the way interviewers ask them.",
      badge: dueCards.length ? `${dueCards.length} due` : undefined,
    },
    {
      href: "/drills/ai-code",
      title: "Review AI code",
      note: "Read code an assistant wrote and find what's wrong before it ships.",
    },
    {
      href: "/mistakes",
      title: "Your mistakes",
      note: "The slips you make most, with your own code, and exercises that target each one.",
      badge: notebook.entries.length ? `${notebook.entries.length} kinds` : undefined,
    },
    {
      href: "/interview",
      title: "Interview room",
      note: "Timed, no hints, scored like the real thing.",
    },
    {
      href: "/map",
      title: "Hands-on lessons",
      note: "Every skill as a short ladder: guess, predict, fix, then write it. Open any skill on your map.",
    },
  ];

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">Practice</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        Keep it sharp. <em>Pick a room.</em>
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
