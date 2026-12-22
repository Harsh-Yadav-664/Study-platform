import { contentLang } from "@/content/i18n/lang";
import { PageIntro } from "@/components/PageIntro";
import { PlanDays } from "@/components/roadmap/PlanDays";
import { PlanSetup } from "@/components/roadmap/PlanSetup";
import { JOB_TAB, TrackSwitch } from "@/components/roadmap/TrackSwitch";
import { requirePageUser } from "@/server/page-auth";
import { getStudyView } from "@/server/roadmap";
import { roadmapTrack, roadmapTrackTabs } from "@/server/tracks";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function PlanPageBody({ searchParams }: { searchParams: Promise<{ track?: string }> }) {
  const user = await requirePageUser();
  const track = await roadmapTrack(user.id, (await searchParams).track);
  const v = await getStudyView(user.id, track);
  const { T } = pageT();

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{v.title} · {T("pl.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("pl.title")} <em>{T("pl.titleEm")}</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        {T("pl.intro")}
      </p>
      <PageIntro page="plan" className="mt-5" />
      <TrackSwitch base="/plan" tabs={roadmapTrackTabs()} current={track} extra={[JOB_TAB]} lang={contentLang()} />

      <div className="mt-8">
        <PlanSetup
          key={track}
          track={track}
          initial={v.settings ? { goal: v.settings.goal, source: v.settings.source, days: v.settings.days, minutesPerDay: v.settings.minutesPerDay } : null}
        />
      </div>

      {v.plan && v.settings && <PlanDays plan={v.plan} lang={contentLang()} />}
    </div>
  );
}

export default async function PlanPage(props: Parameters<typeof PlanPageBody>[0]) {
  return inLang(() => PlanPageBody(props));
}
