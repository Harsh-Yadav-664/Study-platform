import { NextResponse, type NextRequest } from "next/server";
import { z } from "zod";
import { TRACK_IDS } from "@/content/tracks";
import { getServerSession } from "@/server/auth";
import { checkRateLimit } from "@/server/rateLimit";
import { inLang } from "@/lib/i18n/server";
import { searchTopics, type TextPart } from "@/server/search";

export const dynamic = "force-dynamic";

const querySchema = z.object({
  q: z.string().trim().min(1).max(80),
  track: z.enum(TRACK_IDS).optional(),
});

/** What the header box gets for each hit. Only text the topic page shows anyway, never check answers. */
export interface SearchApiHit {
  kind: "topic" | "lesson";
  title: string;
  track: string;
  trackTitle: string;
  stage: string;
  href: string;
  titleParts: TextPart[];
  snippetParts: TextPart[];
}

const HITS = 8;

export async function GET(req: NextRequest) {
  const session = await getServerSession();
  if (!session) return NextResponse.json({ error: "Please start a session first." }, { status: 401 });

  const limit = checkRateLimit(`search:${session.user.id}`, 60, 60_000);
  if (!limit.allowed) {
    return NextResponse.json(
      { error: `Slow down a little. Try again in ${limit.retryAfterSeconds}s.` },
      { status: 429, headers: { "Retry-After": String(limit.retryAfterSeconds) } }
    );
  }

  const params = req.nextUrl.searchParams;
  const parsed = querySchema.safeParse({ q: params.get("q") ?? "", track: params.get("track") || undefined });
  if (!parsed.success) return NextResponse.json({ error: "That search didn't look right." }, { status: 400 });

  const found = await inLang(() => searchTopics(parsed.data.q, { track: parsed.data.track, limit: HITS }));
  const hits: SearchApiHit[] = found.map((h) => ({
    kind: h.kind,
    title: h.title,
    track: h.trackId,
    trackTitle: h.trackTitle,
    stage: h.stageTitle,
    href: h.href,
    titleParts: h.titleParts,
    snippetParts: h.snippetParts,
  }));
  return NextResponse.json({ hits }, { headers: { "Cache-Control": "private, no-store" } });
}
