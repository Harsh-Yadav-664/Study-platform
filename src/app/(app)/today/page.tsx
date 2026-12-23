import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { JudgeNotice, MapMeter, Swatch } from "@/components/bits";
import { FeatureLinks, PLAN_WAYS, PRACTICE_WAYS, PlanDoors, RoadmapSwitch } from "@/components/FeatureLinks";
import { depthLabel } from "@/components/roadmap/labels";
import { contentLang } from "@/content/i18n/lang";
import { t, tf, type DictKey, type Lang } from "@/lib/i18n";
import { requireEnrolledUser } from "@/server/page-auth";
import { getActiveStudyViews, type StudyView } from "@/server/roadmap";
import { focusTrack } from "@/server/tracks";
import { getTodayView, mistakeLabel } from "@/server/views";
import { inLang } from "@/lib/i18n/server";
import { StreakBadge } from "@/components/habit/StreakBadge";
import { getStreakView } from "@/server/habit/daily";
import { getDaily } from "@/server/habit/store";
import { istDay } from "@/server/habit/streak";

function greeting(lang: Lang): string {
  const h = Number(new Intl.DateTimeFormat("en-IN", { hour: "numeric", hour12: false, timeZone: "Asia/Kolkata" }).format(new Date()));
  if (h < 12) return t(lang, "today.morning");
  if (h < 17) return t(lang, "today.afternoon");
  return t(lang, "today.evening");
}

async function TodayPageBody() {
  const { user } = await requireEnrolledUser("/today");
  const [v, studies, streak, daily] = await Promise.all([
    getTodayView(user.id).then((x) => x!),
    focusTrack(user.id).then((focus) => getActiveStudyViews(user.id, focus)),
    getStreakView(user.id),
    getDaily(user.id, istDay()),
  ]);
  const lang = contentLang();
  const T = (k: DictKey) => t(lang, k);
  const daysLeft = v.daysLeft;
  const nothingToday = !v.plan.learn && v.plan.reviews.length === 0 && v.plan.prove.length === 0;

  return (
    <div className="mx-auto max-w-[1360px] grid lg:grid-cols-[1fr_340px]">
      <div className="px-5 md:px-12 py-10">
        <p className="kicker">{v.pathTitle}</p>
        <h1 className="display text-[38px] md:text-[46px] mt-2">
          {greeting(lang)}. <em>{T("today.heresToday")}</em>
        </h1>
        <p className="mt-3 inline-block font-mono text-[14px] border-[1.5px] border-ink px-3 py-1.5 bg-paper-2">
          {tf(lang, "today.about", { n: Math.max(v.plan.minutes, 5), daily: v.dailyMinutes })}
        </p>
        <PageIntro page="today" start={{ href: "/roadmap", label: "intro.today.start" }} className="mt-5" />

        <section className="mt-6 max-w-[760px] sheet p-5 flex flex-wrap items-center gap-4" aria-label={T("daily.kicker")}>
          <div className="flex-1 min-w-[220px]">
            <p className="font-semibold">{daily?.done ? T("daily.todayCardDone") : T("daily.todayCard")}</p>
            <p className="text-[15px] text-ink-2">{T("daily.todayCardNote")}</p>
            <div className="mt-2">
              <StreakBadge s={streak} lang={lang} href={null} />
            </div>
          </div>
          <Link href="/daily" className={`btn btn-sm ${daily?.done ? "btn-paper" : ""}`}>
            {daily?.done ? T("daily.kicker") : T("daily.start")} →
          </Link>
        </section>

        <div className="mt-8 max-w-[760px]">
          <p className="text-[16.5px] mb-3">
            <b>{T("today.yourRoadmap")}</b>{" "}
            <span className="text-ink-2">
              {v.placed ? T("today.switchNote") : T("today.noCheckNote")}
            </span>
          </p>
          <RoadmapSwitch current={null} placed={v.placed} lang={lang} />
        </div>

        <RoadmapToday studies={studies} lang={lang} />

        <div className="mt-10 space-y-10">
          {v.plan.reviews.length > 0 && (
            <section>
              <SectionHead n="1" title={T("today.keep")} note={T("today.keepNote")} />
              <div className="mt-4 sheet p-5 flex flex-wrap items-center gap-4">
                <div className="flex-1 min-w-[220px]">
                  <p className="font-semibold">{tf(lang, v.plan.reviews.length > 1 ? "today.reviewsMany" : "today.reviewsOne", { n: v.plan.reviews.length })}</p>
                  <p className="text-[15px] text-ink-2">{v.plan.reviews.map((r) => r.skill.title).join(" · ")}</p>
                </div>
                <Link href="/review" className="btn btn-sm">
                  {T("today.startReviews")}
                </Link>
              </div>
            </section>
          )}

          {v.plan.prove.length > 0 && (
            <section>
              <SectionHead
                n={v.plan.reviews.length ? "2" : "1"}
                title={T("today.skip")}
                note={T("today.skipNote")}
              />
              <div className="mt-4 grid sm:grid-cols-2 gap-4">
                {v.plan.prove.map(({ skill }) => (
                  <Link key={skill.id} href={`/prove/${skill.id}`} className="sheet p-5 block hover:bg-card transition-colors">
                    <span className="flex items-center gap-2 kicker">
                      <Swatch status={skill.status} lang={lang} /> {T("today.familiar")}
                    </span>
                    <p className="display text-[21px] mt-2">{skill.title}</p>
                    <p className="mt-3 text-[15px] font-semibold text-red">{T("today.proveIt")} →</p>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {v.plan.learn && (
            <section>
              <SectionHead
                n={String(1 + (v.plan.reviews.length ? 1 : 0) + (v.plan.prove.length ? 1 : 0))}
                title={T("today.learnOne")}
                note={T("today.learnNote")}
              />
              <Link href={`/learn/${v.plan.learn.id}`} className="mt-4 sheet p-6 md:p-7 block hover:bg-card transition-colors">
                <span className="tag">{tf(lang, "today.nextSkill", { n: v.plan.learn.minutes })}</span>
                <p className="display text-[30px] md:text-[34px] mt-3">{v.plan.learn.title}</p>
                <p className="mt-2 text-[17px] text-ink-2 max-w-[60ch]">{v.plan.learn.outcome}</p>
                <span className="btn mt-5">{T("today.startLadder")}</span>
              </Link>
              {v.plan.upNext.length > 0 && (
                <p className="mt-4 text-[15px] text-ink-3">
                  {T("today.afterThat")} {v.plan.upNext.map((s) => s.title).join(" → ")}
                </p>
              )}
            </section>
          )}

          {nothingToday && (
            <section className="dashed p-6">
              <p className="display text-[26px]">
                {v.plan.finishedPath ? (
                  <>
                    {T("today.allProven")} <em>{T("today.timeInterview")}</em>
                  </>
                ) : (
                  <>{T("today.nothingDue")}</>
                )}
              </p>
              <Link href="/interview" className="btn mt-4">
                {T("today.openInterview")}
              </Link>
            </section>
          )}
        </div>
      </div>

      <aside className="lg:border-l-[1.5px] border-ink bg-paper-3/70 px-5 md:px-7 py-10 space-y-8">
        <div>
          <p className="kicker">{T("today.yourMap")}</p>
          <div className="mt-3">
            <MapMeter known={v.counts.known} shaky={v.counts.shaky} total={v.counts.total} lang={lang} />
          </div>
          <div className="mt-2 flex justify-between font-mono text-[13px] text-ink-3">
            <span>{tf(lang, "today.proven", { n: v.counts.known })}</span>
            <span>{tf(lang, "today.shaky", { n: v.counts.shaky })}</span>
            <span>{tf(lang, "today.toLearn", { n: v.counts.notLearned })}</span>
          </div>
          <Link href="/map" className="link-quiet text-[14px] mt-3 inline-block">
            {T("today.openMap")}
          </Link>
        </div>
        <div>
          <p className="kicker">{T("header.solvedAlone")}</p>
          <p className="display text-[40px] mt-1">
            {v.solo.solvedAlone}
            <span className="text-[18px] text-ink-3 font-sans"> / {tf(lang, "today.firstTries", { n: v.solo.attempted })}</span>
          </p>
          <p className="text-[14.5px] text-ink-2">{T("today.onlyNumber")}</p>
        </div>
        {v.topMistake && (
          <div>
            <p className="kicker">{T("today.coachMargin")}</p>
            <p className="margin-note mt-3">
              {tf(lang, "today.commonSlip", { label: mistakeLabel(v.topMistake.tag).toLowerCase(), n: v.topMistake.count })}
            </p>
          </div>
        )}
        {daysLeft !== null && (
          <div className="dashed p-4">
            <p className="font-mono text-[13px] text-ink-3">{T("today.target")}</p>
            <p className="display text-[24px]">
              {daysLeft > 0 ? tf(lang, "today.daysLeft", { n: daysLeft }) : T("today.targetReached")}
            </p>
          </div>
        )}
        <FeatureLinks title={T("today.roadmapsPlans")} items={PLAN_WAYS} lang={lang} />
        <FeatureLinks title={T("nav.practice")} items={PRACTICE_WAYS} lang={lang} />
        <JudgeNotice judge={v.judge} lang={lang} />
      </aside>
    </div>
  );
}

function SectionHead({ n, title, note }: { n: string; title: string; note: string }) {
  return (
    <div className="flex items-baseline gap-3 flex-wrap">
      <span className="font-display italic text-red text-[28px] leading-none">{n}</span>
      <h2 className="display text-[24px]">{title}</h2>
      <span className="text-[15px] text-ink-3">{note}</span>
    </div>
  );
}

function planHref(s: StudyView): string {
  return s.key === "jd" ? "/plan/job" : `/plan?track=${s.key}`;
}

/** Today's slice of every plan the learner has made, merged: a topic in two plans shows once. */
function RoadmapToday({ studies, lang }: { studies: StudyView[]; lang: Lang }) {
  const T = (k: DictKey) => t(lang, k);
  const active = studies.filter((s) => s.settings);
  if (active.length === 0) {
    return (
      <section className="mt-8">
        <p className="text-[16.5px]">
          <b>{T("today.deadline")}</b> <span className="text-ink-2">{T("today.deadlineNote")}</span>
        </p>
        <div className="mt-3">
          <PlanDoors withRoadmap={false} lang={lang} />
        </div>
      </section>
    );
  }

  const many = active.length > 1;
  const seen = new Set<string>();
  const blocks: { key: string; plan: string; block: NonNullable<StudyView["plan"]>["days"][number]["blocks"][number] }[] = [];
  for (const s of active) {
    for (const b of s.plan?.days[0]?.blocks ?? []) {
      const key = `${b.topicId}${b.practice ? "-p" : ""}`;
      if (seen.has(key)) continue;
      seen.add(key);
      blocks.push({ key, plan: s.title, block: b });
    }
  }
  const recallSeen = new Set<string>();
  const recall = active.flatMap((s) => s.recall).filter((r) => (recallSeen.has(r.id) ? false : (recallSeen.add(r.id), true)));
  const dueCards = active[0].dueCards;
  const first = active[0];

  return (
    <section className="mt-8 sheet p-5 md:p-6">
      <div className="flex items-baseline justify-between gap-4 flex-wrap">
        <h2 className="display text-[22px]">
          {many ? T("today.plansToday") : tf(lang, "today.planDay", { title: first.title, day: first.settings!.dayNumber, days: first.settings!.days })}
        </h2>
        {!many && (
          <Link href={planHref(first)} className="link-quiet text-[14px]">
            {T("today.wholePlan")}
          </Link>
        )}
      </div>
      {many && (
        <p className="mt-1 text-[14px] text-ink-3">
          {active.map((s, i) => (
            <span key={s.key}>
              {i > 0 && " · "}
              <Link href={planHref(s)} className="link-quiet">
                {s.title}
              </Link>{" "}
              {tf(lang, "today.dayOf", { day: s.settings!.dayNumber, days: s.settings!.days })}
            </span>
          ))}
        </p>
      )}
      {blocks.length > 0 ? (
        <ul className="mt-3 divide-y divide-dashed divide-rule">
          {blocks.map(({ key, plan, block: b }) => (
            <li key={key}>
              <Link
                href={b.practice ? `/learn/${b.practice.id}` : `/roadmap/${b.topicId}`}
                className="py-2.5 grid grid-cols-[76px_1fr_auto] gap-3 items-baseline group"
              >
                <span className="font-mono text-[12.5px] uppercase tracking-wide text-ink-3">{b.practice ? T("plan.practice") : depthLabel(lang, b.depth)}</span>
                <span>
                  <span className="font-semibold group-hover:text-red transition-colors">{b.practice ? b.practice.title : b.title}</span>
                  {many && <span className="ml-2 font-mono text-[12.5px] text-ink-4">{plan}</span>}
                </span>
                <span className="font-mono text-[13px] text-ink-3">{tf(lang, "topic.min", { n: b.minutes })}</span>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-3 text-[15.5px] text-ink-2">{T("today.allDone")}</p>
      )}
      {(recall.length > 0 || dueCards > 0) && (
        <p className="mt-4 text-[15px] text-ink-2">
          {T("today.recall")}{" "}
          {recall.map((r, i) => (
            <span key={r.id}>
              {i > 0 && ", "}
              <Link href={`/roadmap/${r.id}`} className="link-quiet">
                {r.title}
              </Link>
            </span>
          ))}
          {recall.length > 0 && dueCards > 0 && ` ${T("today.and")} `}
          {dueCards > 0 && (
            <Link href="/questions" className="link-quiet">
              {tf(lang, dueCards > 1 ? "today.cardsMany" : "today.cardsOne", { n: dueCards })}
            </Link>
          )}
        </p>
      )}
    </section>
  );
}

export default async function TodayPage() {
  return inLang(() => TodayPageBody());
}
