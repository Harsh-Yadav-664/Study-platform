import { z } from "zod";
import { allTopics, hasRoadmap, roadmapTracks, stages } from "@/content/roadmap";
import { getTrack, isTrackId, TRACK_IDS } from "@/content/tracks";
import { PageIntro } from "@/components/PageIntro";
import { QuizRun } from "@/components/quiz/QuizRun";
import { QuizSetup, type SetupTrack, type SetupValues } from "@/components/quiz/QuizSetup";
import { t } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import * as rs from "@/server/learner/roadmapStore";
import { requirePageUser } from "@/server/page-auth";
import { getQuiz, isStudied, isWeak, QUIZ_SCOPES, stageExists } from "@/server/quiz";
import { focusTrack } from "@/server/tracks";

type Params = Record<string, string | string[] | undefined>;

const one = (v: string | string[] | undefined) => (Array.isArray(v) ? v[0] : v);

const quizSchema = z.object({
  track: z.enum(TRACK_IDS).refine((x) => hasRoadmap(x)),
  scope: z.enum(QUIZ_SCOPES),
  count: z.coerce.number().int().pipe(z.union([z.literal(10), z.literal(20)])),
  stage: z.coerce.number().int().min(0).max(99).optional(),
});

/** The setup form, filled with these settings. */
function changeHref(v: SetupValues): string {
  const p = new URLSearchParams({ track: v.track, scope: v.scope, count: String(v.count), edit: "1" });
  if (v.scope === "stage" && v.stage !== null) p.set("stage", String(v.stage));
  return `/quiz?${p.toString()}`;
}

/** Every roadmap track with its stages and how many topics the learner has studied and finds weak. */
async function setupTracks(userId: string): Promise<SetupTrack[]> {
  const [progress, plans] = await Promise.all([rs.getTopicProgress(userId), rs.getStudyPlans(userId)]);
  const now = new Date();
  return roadmapTracks().map((id) => {
    const plan = plans.find((p) => p.planKey === id);
    const deadline = plan ? rs.planDeadline(plan) : null;
    const topics = allTopics(id);
    return {
      id,
      title: getTrack(id).title,
      stages: stages(id).map((s) => ({ no: s.no, title: s.title, topics: s.topics.length })),
      studied: topics.filter((tp) => isStudied(progress.get(tp.id))).length,
      weak: topics.filter((tp) => isWeak(progress.get(tp.id), deadline, now)).length,
    };
  });
}

async function QuizPageBody({ searchParams }: { searchParams: Promise<Params> }) {
  const user = await requirePageUser();
  const [lang, sp] = await Promise.all([getLang(), searchParams]);
  const parsed = quizSchema.safeParse({
    track: one(sp.track),
    scope: one(sp.scope),
    count: one(sp.count),
    stage: one(sp.stage) || undefined,
  });
  const valid =
    parsed.success && (parsed.data.scope !== "stage" || (parsed.data.stage !== undefined && stageExists(parsed.data.track, parsed.data.stage)));
  const editing = one(sp.edit) === "1";

  const heading = (
    <>
      <p className="kicker">{t(lang, "quiz.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "quiz.heading")} <em>{t(lang, "quiz.headingEm")}</em>
      </h1>
      <PageIntro page="quiz" className="mt-5" />
    </>
  );

  if (!valid || editing) {
    const [tracks, focus] = await Promise.all([setupTracks(user.id), focusTrack(user.id)]);
    const fromUrl = parsed.success ? parsed.data : null;
    const asked = one(sp.track);
    const track = fromUrl?.track ?? (isTrackId(asked) && hasRoadmap(asked) ? asked : hasRoadmap(focus) ? focus : tracks[0]?.id);
    const initial: SetupValues = {
      track: track ?? "python",
      scope: fromUrl?.scope ?? "all",
      stage: fromUrl?.stage ?? null,
      count: fromUrl?.count ?? 10,
    };
    return (
      <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
        {heading}
        <div className="mt-8">
          <QuizSetup tracks={tracks} initial={initial} />
        </div>
      </div>
    );
  }

  const { track, scope, count, stage } = parsed.data;
  const quiz = await getQuiz(user.id, { track, scope, count, stageId: stage });

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      {heading}
      <p className="mt-6 font-mono text-[13px] tracking-wide uppercase text-ink-3">
        {getTrack(track).title} ·{" "}
        {scope === "stage" && stage !== undefined
          ? `${t(lang, "quiz.stage")} ${stage}: ${stages(track).find((s) => s.no === stage)?.title ?? ""}`
          : t(lang, `quiz.scope.${scope}`)}
      </p>
      <div className="mt-3">
        <QuizRun key={quiz.seed} checks={quiz.checks} seed={quiz.seed} note={quiz.note} changeHref={changeHref({ track, scope, count, stage: stage ?? null })} />
      </div>
    </div>
  );
}

export default async function QuizPage(props: Parameters<typeof QuizPageBody>[0]) {
  return inLang(() => QuizPageBody(props));
}
