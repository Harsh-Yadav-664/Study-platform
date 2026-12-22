import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { JudgeNotice, MapMeter, Swatch } from "@/components/bits";
import { FeatureLinks, PLAN_WAYS, PRACTICE_WAYS, PlanDoors, RoadmapSwitch } from "@/components/FeatureLinks";
import { DEPTH_LABEL } from "@/components/roadmap/labels";
import { requireEnrolledUser } from "@/server/page-auth";
import { getActiveStudyViews, type StudyView } from "@/server/roadmap";
import { focusTrack } from "@/server/tracks";
import { getTodayView, mistakeLabel } from "@/server/views";
import { inLang } from "@/lib/i18n/server";

function greeting(): string {
  const h = Number(new Intl.DateTimeFormat("en-IN", { hour: "numeric", hour12: false, timeZone: "Asia/Kolkata" }).format(new Date()));
  if (h < 12) return "Morning";
  if (h < 17) return "Afternoon";
  return "Evening";
}

async function TodayPageBody() {
  const { user } = await requireEnrolledUser("/today");
  const [v, studies] = await Promise.all([
    getTodayView(user.id).then((x) => x!),
    focusTrack(user.id).then((focus) => getActiveStudyViews(user.id, focus)),
  ]);
  const daysLeft = v.daysLeft;
  const nothingToday = !v.plan.learn && v.plan.reviews.length === 0 && v.plan.prove.length === 0;

  return (
    <div className="mx-auto max-w-[1360px] grid lg:grid-cols-[1fr_340px]">
      <div className="px-5 md:px-12 py-10">
        <p className="kicker">{v.pathTitle}</p>
        <h1 className="display text-[38px] md:text-[46px] mt-2">
          {greeting()}. <em>Here&apos;s today.</em>
        </h1>
        <p className="mt-3 inline-block font-mono text-[14px] border-[1.5px] border-ink px-3 py-1.5 bg-paper-2">
          About {Math.max(v.plan.minutes, 5)} min · your plan is {v.dailyMinutes} min a day
        </p>
        <PageIntro page="today" start={{ href: "/roadmap", label: "intro.today.start" }} className="mt-5" />

        <div className="mt-8 max-w-[760px]">
          <p className="text-[16.5px] mb-3">
            <b>Your roadmap.</b>{" "}
            <span className="text-ink-2">
              {v.placed ? "Switch between your path and the full syllabus any time." : "You haven't taken the 5-minute check, so your path starts from zero. The full roadmap is open either way."}
            </span>
          </p>
          <RoadmapSwitch current={null} placed={v.placed} />
        </div>

        <RoadmapToday studies={studies} />

        <div className="mt-10 space-y-10">
          {v.plan.reviews.length > 0 && (
            <section>
              <SectionHead n="1" title="Keep what you learned" note="Reviews are due right before you'd forget." />
              <div className="mt-4 sheet p-5 flex flex-wrap items-center gap-4">
                <div className="flex-1 min-w-[220px]">
                  <p className="font-semibold">{v.plan.reviews.length} quick review{v.plan.reviews.length > 1 ? "s" : ""}</p>
                  <p className="text-[15px] text-ink-2">{v.plan.reviews.map((r) => r.skill.title).join(" · ")}</p>
                </div>
                <Link href="/review" className="btn btn-sm">
                  Start reviews
                </Link>
              </div>
            </section>
          )}

          {v.plan.prove.length > 0 && (
            <section>
              <SectionHead
                n={v.plan.reviews.length ? "2" : "1"}
                title="Skip what you know"
                note="Two solo questions each. Pass and the lesson is skipped."
              />
              <div className="mt-4 grid sm:grid-cols-2 gap-4">
                {v.plan.prove.map(({ skill }) => (
                  <Link key={skill.id} href={`/prove/${skill.id}`} className="sheet p-5 block hover:bg-card transition-colors">
                    <span className="flex items-center gap-2 kicker">
                      <Swatch status={skill.status} /> looks familiar
                    </span>
                    <p className="display text-[21px] mt-2">{skill.title}</p>
                    <p className="mt-3 text-[15px] font-semibold text-red">Prove it →</p>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {v.plan.learn && (
            <section>
              <SectionHead
                n={String(1 + (v.plan.reviews.length ? 1 : 0) + (v.plan.prove.length ? 1 : 0))}
                title="Learn one new thing"
                note="One skill a day is plenty if you finish its ladder."
              />
              <Link href={`/learn/${v.plan.learn.id}`} className="mt-4 sheet p-6 md:p-7 block hover:bg-card transition-colors">
                <span className="tag">NEXT SKILL · {v.plan.learn.minutes} MIN</span>
                <p className="display text-[30px] md:text-[34px] mt-3">{v.plan.learn.title}</p>
                <p className="mt-2 text-[17px] text-ink-2 max-w-[60ch]">{v.plan.learn.outcome}</p>
                <span className="btn mt-5">Start the ladder</span>
              </Link>
              {v.plan.upNext.length > 0 && (
                <p className="mt-4 text-[15px] text-ink-3">
                  After that: {v.plan.upNext.map((s) => s.title).join(" → ")}
                </p>
              )}
            </section>
          )}

          {nothingToday && (
            <section className="dashed p-6">
              <p className="display text-[26px]">
                {v.plan.finishedPath ? (
                  <>
                    Every skill on this path is proven. <em>Time for the interview room.</em>
                  </>
                ) : (
                  <>Nothing due right now.</>
                )}
              </p>
              <Link href="/interview" className="btn mt-4">
                Open the interview room
              </Link>
            </section>
          )}
        </div>
      </div>

      <aside className="lg:border-l-[1.5px] border-ink bg-paper-3/70 px-5 md:px-7 py-10 space-y-8">
        <div>
          <p className="kicker">Your map</p>
          <div className="mt-3">
            <MapMeter known={v.counts.known} shaky={v.counts.shaky} total={v.counts.total} />
          </div>
          <div className="mt-2 flex justify-between font-mono text-[13px] text-ink-3">
            <span>{v.counts.known} proven</span>
            <span>{v.counts.shaky} shaky</span>
            <span>{v.counts.notLearned} to learn</span>
          </div>
          <Link href="/map" className="link-quiet text-[14px] mt-3 inline-block">
            Open the map
          </Link>
        </div>
        <div>
          <p className="kicker">Solved alone</p>
          <p className="display text-[40px] mt-1">
            {v.solo.solvedAlone}
            <span className="text-[18px] text-ink-3 font-sans"> / {v.solo.attempted} first tries</span>
          </p>
          <p className="text-[14.5px] text-ink-2">The only number we track. No hints, first try.</p>
        </div>
        {v.topMistake && (
          <div>
            <p className="kicker">Coach, in the margin</p>
            <p className="margin-note mt-3">
              Your most common slip so far: {mistakeLabel(v.topMistake.tag).toLowerCase()} ({v.topMistake.count}×). Watch for it today.
            </p>
          </div>
        )}
        {daysLeft !== null && (
          <div className="dashed p-4">
            <p className="font-mono text-[13px] text-ink-3">TARGET</p>
            <p className="display text-[24px]">
              {daysLeft > 0 ? `${daysLeft} days left` : "Target date reached"}
            </p>
          </div>
        )}
        <FeatureLinks title="Roadmaps and plans" items={PLAN_WAYS} />
        <FeatureLinks title="Practice" items={PRACTICE_WAYS} />
        <JudgeNotice judge={v.judge} />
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
function RoadmapToday({ studies }: { studies: StudyView[] }) {
  const active = studies.filter((s) => s.settings);
  if (active.length === 0) {
    return (
      <section className="mt-8">
        <p className="text-[16.5px]">
          <b>Got a deadline?</b> <span className="text-ink-2">Make a plan and today fills with the right topics.</span>
        </p>
        <div className="mt-3">
          <PlanDoors withRoadmap={false} />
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
          {many ? "Your plans today" : `${first.title}, day ${first.settings!.dayNumber} of ${first.settings!.days}`}
        </h2>
        {!many && (
          <Link href={planHref(first)} className="link-quiet text-[14px]">
            Whole plan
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
              day {s.settings!.dayNumber} of {s.settings!.days}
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
                <span className="font-mono text-[12.5px] uppercase tracking-wide text-ink-3">{b.practice ? "Practice" : DEPTH_LABEL[b.depth]}</span>
                <span>
                  <span className="font-semibold group-hover:text-red transition-colors">{b.practice ? b.practice.title : b.title}</span>
                  {many && <span className="ml-2 font-mono text-[12.5px] text-ink-4">{plan}</span>}
                </span>
                <span className="font-mono text-[13px] text-ink-3">{b.minutes} min</span>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-3 text-[15.5px] text-ink-2">Every topic in your goal is done. Today is recall.</p>
      )}
      {(recall.length > 0 || dueCards > 0) && (
        <p className="mt-4 text-[15px] text-ink-2">
          Recall:{" "}
          {recall.map((r, i) => (
            <span key={r.id}>
              {i > 0 && ", "}
              <Link href={`/roadmap/${r.id}`} className="link-quiet">
                {r.title}
              </Link>
            </span>
          ))}
          {recall.length > 0 && dueCards > 0 && " and "}
          {dueCards > 0 && (
            <Link href="/questions" className="link-quiet">
              {dueCards} interview question{dueCards > 1 ? "s" : ""}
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
