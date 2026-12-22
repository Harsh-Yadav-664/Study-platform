"use server";

import { z } from "zod";
import { hasRoadmap } from "@/content/roadmap";
import { TRACK_IDS } from "@/content/tracks";
import { EXAM_KINDS } from "@/server/exams/engine";
import { ExamRule, finishExam, getExam, issueCertificate, openSection, startExam, submitSection } from "@/server/exams";
import { ActionError, requestHost, requireUser, run, type ActionResult } from "./guard";

const startSchema = z.object({ kind: z.enum(EXAM_KINDS), track: z.enum(TRACK_IDS) });

const GATE_MESSAGE: Record<string, string> = {
  guest: "Save your progress with an account first: a certificate carries your name.",
  locked: "Finish more of this subject's roadmap to unlock the certificate exam.",
  cooldown: "You can take this exam again a week after your last attempt.",
};

function rule(err: unknown): never {
  if (err instanceof ExamRule) throw new ActionError(GATE_MESSAGE[err.message] ?? err.message, "forbidden");
  throw err;
}

export async function beginExam(input: z.infer<typeof startSchema>): Promise<ActionResult<{ id: string }>> {
  return run(async () => {
    const user = await requireUser("exam-start", 5);
    const data = startSchema.parse(input);
    if (!hasRoadmap(data.track)) throw new ActionError("That subject has no questions yet.", "invalid");
    const id = await startExam(user, data.kind, data.track).catch(rule);
    return { id };
  });
}

const openSchema = z.object({ id: z.string().uuid(), index: z.number().int().min(0).max(10) });

export async function beginSection(input: z.infer<typeof openSchema>): Promise<ActionResult<{ opened: true }>> {
  return run(async () => {
    const user = await requireUser("exam-section", 20);
    const data = openSchema.parse(input);
    await openSection(user.id, data.id, data.index).catch(rule);
    return { opened: true as const };
  });
}

const answerSchema = z.object({
  id: z.string().max(100),
  choice: z.number().int().min(0).max(8).nullable().optional(),
  lineIds: z.array(z.string().max(40)).max(12).optional(),
  code: z.string().max(20_000).optional(),
});

const submitSchema = z.object({
  id: z.string().uuid(),
  index: z.number().int().min(0).max(10),
  answers: z.array(answerSchema).max(60),
});

/** Grade a section on the server. Coding answers run their hidden tests here. */
export async function submitExamSection(input: z.infer<typeof submitSchema>): Promise<ActionResult<{ finished: boolean }>> {
  return run(async () => {
    const user = await requireUser("exam-submit", 12);
    const data = submitSchema.parse(input);
    const res = await submitSection(user.id, data.id, data.index, data.answers, await requestHost()).catch(rule);
    if (res.finished) await issueCertificate(user, data.id);
    return res;
  });
}

/** End the test now: anything not submitted scores zero. */
export async function endExam(input: { id: string }): Promise<ActionResult<{ finished: true }>> {
  return run(async () => {
    const user = await requireUser("exam-submit", 12);
    const { id } = z.object({ id: z.string().uuid() }).parse(input);
    if (!(await getExam(user.id, id))) throw new ActionError("Test not found.", "invalid");
    await finishExam(user.id, id);
    await issueCertificate(user, id);
    return { finished: true as const };
  });
}
