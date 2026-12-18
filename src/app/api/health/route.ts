import { NextResponse } from "next/server";
import { sql } from "drizzle-orm";
import pkg from "../../../../package.json";
import { describeLlm } from "@/server/coach/llm";
import { getDb } from "@/server/db";
import { judgeMode } from "@/server/judge";
import { checkRateLimit, getClientIdentifier } from "@/server/rateLimit";

export const dynamic = "force-dynamic";

export interface Health {
  ok: boolean;
  db: "ok" | "error";
  ai: string;
  judge: "judge0" | "local" | "off";
  version: string;
}

const DB_TIMEOUT_MS = 3000;

async function pingDb(): Promise<boolean> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  try {
    const timeout = new Promise<never>((_, reject) => {
      timer = setTimeout(() => reject(new Error("timeout")), DB_TIMEOUT_MS);
    });
    await Promise.race([getDb().then((db) => db.execute(sql`select 1`)), timeout]);
    return true;
  } catch {
    return false;
  } finally {
    clearTimeout(timer);
  }
}

/** For uptime checks and the deploy guide's last step. No session, no secrets, no error details. */
export async function GET(req: Request) {
  const limit = checkRateLimit(`health:${getClientIdentifier(req.headers)}`, 30, 60_000);
  if (!limit.allowed) {
    return NextResponse.json({ error: "Too many checks." }, { status: 429, headers: { "Retry-After": String(limit.retryAfterSeconds) } });
  }
  const dbOk = await pingDb();
  const commit = process.env.VERCEL_GIT_COMMIT_SHA?.slice(0, 7);
  const body: Health = {
    ok: dbOk,
    db: dbOk ? "ok" : "error",
    ai: describeLlm().provider,
    judge: judgeMode(),
    version: commit ? `${pkg.version}+${commit}` : pkg.version,
  };
  return NextResponse.json(body, { status: dbOk ? 200 : 503, headers: { "Cache-Control": "no-store" } });
}
