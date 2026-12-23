import { NextResponse, type NextRequest } from "next/server";
import { z } from "zod";
import { allTopics, getTopic, hasRoadmap } from "@/content/roadmap";
import { TRACK_IDS } from "@/content/tracks";
import { t } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { getServerSession } from "@/server/auth";
import { cardRows, toCsv, toTsv } from "@/server/export/cards";
import { checkRateLimit } from "@/server/rateLimit";

export const dynamic = "force-dynamic";

const querySchema = z
  .object({
    topic: z.string().regex(/^[a-z0-9-]+$/).max(80).optional(),
    track: z.enum(TRACK_IDS).optional(),
    format: z.enum(["tsv", "csv"]).default("tsv"),
  })
  .refine((q) => Boolean(q.topic) !== Boolean(q.track), "Give a topic or a track");

/** Interview cards and memory hooks as a file for Anki or any flashcard app, in the learner's language. */
export async function GET(req: NextRequest) {
  const session = await getServerSession();
  if (!session) return NextResponse.json({ error: "Please start a session first." }, { status: 401 });
  const limit = checkRateLimit(`export:${session.user.id}`, 20, 60_000);
  if (!limit.allowed) return NextResponse.json({ error: "Slow down a little." }, { status: 429 });
  const parsed = querySchema.safeParse(Object.fromEntries(req.nextUrl.searchParams));
  if (!parsed.success) return NextResponse.json({ error: "That request didn't look right." }, { status: 400 });
  const q = parsed.data;

  return inLang(async () => {
    const lang = await getLang();
    const topics = q.topic ? [getTopic(q.topic)].filter((x) => x !== undefined) : q.track && hasRoadmap(q.track) ? allTopics(q.track) : [];
    if (topics.length === 0) return NextResponse.json({ error: "Nothing to export." }, { status: 404 });
    const rows = cardRows(topics, { alsoAsked: t(lang, "cards.alsoAsked"), hook: t(lang, "cards.hook"), trap: t(lang, "cards.trap") });
    const body = q.format === "csv" ? toCsv(rows) : toTsv(rows);
    const name = `logicforge-${q.topic ?? q.track}-${lang}-cards.${q.format}`;
    return new NextResponse(body, {
      headers: {
        "Content-Type": q.format === "csv" ? "text/csv; charset=utf-8" : "text/tab-separated-values; charset=utf-8",
        "Content-Disposition": `attachment; filename="${name}"`,
        "Cache-Control": "private, no-store",
      },
    });
  });
}
