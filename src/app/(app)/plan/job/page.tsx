import { contentLang } from "@/content/i18n/lang";
import { PageIntro } from "@/components/PageIntro";
import { JobPlanner } from "@/components/roadmap/JobPlanner";
import { PlanDays } from "@/components/roadmap/PlanDays";
import { JOB_TAB, TrackSwitch } from "@/components/roadmap/TrackSwitch";
import { requirePageUser } from "@/server/page-auth";
import { getStudyView } from "@/server/roadmap";
import { roadmapTrackTabs } from "@/server/tracks";
import { inLang } from "@/lib/i18n/server";

async function JobPlanPageBody() {
  const user = await requirePageUser();
  const v = await getStudyView(user.id, "jd");

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">Plan · from a job ad</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        Paste the job ad. <em>See the gap.</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        We match the ad against what this site teaches, show what you already cover, and say plainly what it asks for that
        we don&apos;t teach yet. Then build a plan for the rest, in the days you have.
      </p>
      <PageIntro page="planJob" className="mt-5" />
      <TrackSwitch base="/plan" tabs={roadmapTrackTabs()} current="jd" extra={[JOB_TAB]} />

      <div className="mt-8">
        <JobPlanner hasPlan={v.settings !== null} />
      </div>

      {v.plan && v.settings && (
        <>
          <p className="kicker mt-12 -mb-10">Your saved job plan · {v.title}</p>
          <PlanDays plan={v.plan} lang={contentLang()} />
        </>
      )}
    </div>
  );
}

export default async function JobPlanPage() {
  return inLang(() => JobPlanPageBody());
}
