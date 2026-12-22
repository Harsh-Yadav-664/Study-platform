import { headers } from "next/headers";
import { inLang } from "@/lib/i18n/server";
import { getServerSession } from "@/server/auth";
import { checkRateLimit } from "@/server/rateLimit";

export type ActionResult<T> = { ok: true; data: T } | { ok: false; error: string; code?: "auth" | "rate" | "invalid" | "forbidden" | "unavailable" };

export class ActionError extends Error {
  constructor(message: string, readonly code: NonNullable<Extract<ActionResult<never>, { ok: false }>["code"]>) {
    super(message);
  }
}

/** Every server action: signed-in user (guest counts), per-user rate limit. */
export async function requireUser(bucket: string, max: number, windowMs = 60_000) {
  const session = await getServerSession();
  if (!session) throw new ActionError("Please start a session first.", "auth");
  const limit = checkRateLimit(`${bucket}:${session.user.id}`, max, windowMs);
  if (!limit.allowed) throw new ActionError(`Slow down a little. Try again in ${limit.retryAfterSeconds}s.`, "rate");
  return session.user;
}

export async function requestHost(): Promise<string | null> {
  return (await headers()).get("host");
}

export async function run<T>(fn: () => Promise<T>): Promise<ActionResult<T>> {
  try {
    return { ok: true, data: await inLang(fn) };
  } catch (err) {
    if (err instanceof ActionError) return { ok: false, error: err.message, code: err.code };
    if (err && typeof err === "object" && "issues" in err) return { ok: false, error: "That request didn't look right.", code: "invalid" };
    console.error("[action]", err);
    return { ok: false, error: "Something went wrong on our side. Try again." };
  }
}
