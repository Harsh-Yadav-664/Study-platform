import { NextResponse, type NextRequest } from "next/server";
import { z } from "zod";
import { getServerSession } from "@/server/auth";
import { checkRateLimit } from "@/server/rateLimit";
import { synthesize, ttsAvailable, TTS_MAX_CHARS } from "@/server/tts";

export const dynamic = "force-dynamic";

/** Whether the natural (AI) read-aloud voice is set up on this site. */
export async function GET() {
  return NextResponse.json({ available: ttsAvailable() });
}

const bodySchema = z.object({
  text: z.string().trim().min(1).max(TTS_MAX_CHARS),
  lang: z.enum(["en", "hi"]),
});

/** One sentence of lesson text, read by the natural voice, as WAV. Signed-in learners (guests too) only. */
export async function POST(req: NextRequest) {
  if (!ttsAvailable()) return NextResponse.json({ error: "off" }, { status: 404 });
  const session = await getServerSession();
  if (!session) return NextResponse.json({ error: "auth" }, { status: 401 });
  const limit = checkRateLimit(`tts:${session.user.id}`, 90, 60_000);
  if (!limit.allowed) return NextResponse.json({ error: "rate" }, { status: 429 });
  const parsed = bodySchema.safeParse(await req.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ error: "invalid" }, { status: 400 });
  const out = await synthesize(parsed.data.text, parsed.data.lang);
  if (!out.ok) return NextResponse.json({ error: out.error }, { status: 502 });
  return new NextResponse(new Uint8Array(out.wav), {
    headers: { "Content-Type": "audio/wav", "Cache-Control": "private, max-age=86400" },
  });
}
