import { contentLang } from "@/content/i18n/lang";
import { PageIntro } from "@/components/PageIntro";
import { JobPlanner } from "@/components/roadmap/JobPlanner";
import { PlanDays } from "@/components/roadmap/PlanDays";
import { JOB_TAB, TrackSwitch } from "@/components/roadmap/TrackSwitch";
import { requirePageUser } from "@/server/page-auth";
import { getStudyView } from "@/server/roadmap";
import { roadmapTrackTabs } from "@/server/tracks";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function JobPlanPageBody() {
  const user = await requirePageUser();
  const v = await getStudyView(user.id, "jd");
  const { T } = pageT();

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{T("jb.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("jb.title")} <em>{T("jb.titleEm")}</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        {T("jb.intro")}
      </p>
      <PageIntro page="planJob" className="mt-5" />
      <TrackSwitch base="/plan" tabs={roadmapTrackTabs()} current="jd" extra={[JOB_TAB]} lang={contentLang()} />

      <div className="mt-8">
        <JobPlanner hasPlan={v.settings !== null} />
      </div>

      {v.plan && v.settings && (
        <>
          <p className="kicker mt-12 -mb-10">{T("jb.saved")} · {v.title}</p>
          <PlanDays plan={v.plan} lang={contentLang()} />
        </>
      )}
    </div>
  );
}

export default async function JobPlanPage() {
  return inLang(() => JobPlanPageBody());
}
