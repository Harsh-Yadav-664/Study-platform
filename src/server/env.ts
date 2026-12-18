import { z } from "zod";
import { resolveLlmConfig } from "@/server/coach/llm";

/**
 * Checks the server environment once at startup (src/instrumentation.ts).
 *
 * A production deploy (NODE_ENV=production, not the local demo) must have a real database,
 * a strong auth secret and its public https address. Optional features are checked for
 * half-done setup (a Google id without its secret, an AI provider without a key, ...).
 * In production any error makes startup fail (no page is served) with a clear list; locally everything is a warning.
 *
 * This file reads env vars only. It never prints a value, only the variable's name.
 */

type Env = Record<string, string | undefined>;

export interface EnvProblem {
  level: "error" | "warning";
  /** The variable (or variables) the problem is about */
  key: string;
  message: string;
}

const str = (env: Env, k: string) => env[k]?.trim() ?? "";

/** True on a real deploy. `npm run demo` runs `next start` too, but sets LOGICFORGE_LOCAL_DEMO=1. */
export function isProductionDeploy(env: Env = process.env): boolean {
  return env.NODE_ENV === "production" && str(env, "LOGICFORGE_LOCAL_DEMO") !== "1";
}

/** The public address of the site, for links in mail, the sitemap and robots.txt. */
export function siteUrl(env: Env = process.env): string {
  const raw = str(env, "NEXT_PUBLIC_SITE_URL") || str(env, "BETTER_AUTH_URL") || "http://localhost:3000";
  return raw.replace(/\/+$/, "");
}

const httpUrl = z.url({ protocol: /^https?$/ });
const httpsUrl = z.url({ protocol: /^https$/ });
const postgresUrl = z.url({ protocol: /^postgres(ql)?$/ });
const nonNegativeInt = z.coerce.number().int().min(0);
const email = z.email();

const LOCAL_HOST = /^https?:\/\/(localhost|127\.0\.0\.1|\[::1\])(:\d+)?(\/|$)/i;

/** NEXT_PUBLIC_ values are sent to every browser. Only these may look like keys. */
const PUBLIC_ALLOWED = new Set(["NEXT_PUBLIC_SENTRY_DSN", "NEXT_PUBLIC_SITE_URL"]);

/** Every problem with the environment. Empty means good to go. */
export function checkEnv(env: Env = process.env): EnvProblem[] {
  const prod = isProductionDeploy(env);
  const out: EnvProblem[] = [];
  /** An error in production, a warning anywhere else. */
  const bad = (key: string, message: string) => out.push({ level: prod ? "error" : "warning", key, message });
  const warn = (key: string, message: string) => out.push({ level: "warning", key, message });
  const set = (k: string) => str(env, k) !== "";

  // --- Database ---
  const dbUrl = str(env, "DATABASE_URL");
  if (!dbUrl) {
    if (prod) bad("DATABASE_URL", "DATABASE_URL is required in production (a Postgres URL, e.g. from Neon).");
  } else if (!postgresUrl.safeParse(dbUrl).success) {
    bad("DATABASE_URL", "DATABASE_URL must start with postgres:// or postgresql://.");
  }

  // --- Auth ---
  const secret = str(env, "BETTER_AUTH_SECRET");
  if (!secret) {
    if (prod) bad("BETTER_AUTH_SECRET", "BETTER_AUTH_SECRET is required in production (32+ random characters).");
    else if (dbUrl) bad("BETTER_AUTH_SECRET", "BETTER_AUTH_SECRET is required whenever DATABASE_URL is set.");
  } else if (secret.length < 32) {
    bad("BETTER_AUTH_SECRET", "BETTER_AUTH_SECRET is too short: use 32 or more random characters.");
  }

  const authUrl = str(env, "BETTER_AUTH_URL");
  if (prod) {
    if (!authUrl) bad("BETTER_AUTH_URL", "BETTER_AUTH_URL is required in production: the site's public https address.");
    else if (!httpsUrl.safeParse(authUrl).success) bad("BETTER_AUTH_URL", "BETTER_AUTH_URL must be an https:// address in production.");
    else if (LOCAL_HOST.test(authUrl)) bad("BETTER_AUTH_URL", "BETTER_AUTH_URL points at localhost; use the public address.");
  } else if (authUrl && !httpUrl.safeParse(authUrl).success) {
    bad("BETTER_AUTH_URL", "BETTER_AUTH_URL must be a full address like http://localhost:3000.");
  }
  const siteUrlRaw = str(env, "NEXT_PUBLIC_SITE_URL");
  if (siteUrlRaw && !(prod ? httpsUrl : httpUrl).safeParse(siteUrlRaw).success) {
    bad("NEXT_PUBLIC_SITE_URL", `NEXT_PUBLIC_SITE_URL must be a full ${prod ? "https://" : ""}address.`);
  }

  if (set("GOOGLE_CLIENT_ID") !== set("GOOGLE_CLIENT_SECRET")) {
    bad("GOOGLE_CLIENT_ID", "Google sign-in needs both GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET (or neither).");
  }

  // --- Email (password reset) ---
  if (set("RESEND_API_KEY") !== set("EMAIL_FROM")) {
    bad("RESEND_API_KEY", "Password reset email needs both RESEND_API_KEY and EMAIL_FROM (or neither).");
  } else if (set("EMAIL_FROM")) {
    const from = str(env, "EMAIL_FROM");
    const address = /<([^>]+)>\s*$/.exec(from)?.[1] ?? from;
    if (!email.safeParse(address).success) bad("EMAIL_FROM", 'EMAIL_FROM must be an address like "LogicForge <hello@yourdomain.com>".');
  }

  // --- AI coach ---
  const ai = resolveLlmConfig(env);
  if (!ai.ok && ai.reason) bad("AI_PROVIDER", `AI coach: ${ai.reason} Until it's fixed the built-in coach answers.`);
  if (set("AI_DAILY_LIMIT") && !nonNegativeInt.safeParse(str(env, "AI_DAILY_LIMIT")).success) {
    bad("AI_DAILY_LIMIT", "AI_DAILY_LIMIT must be a whole number (0 turns the AI off).");
  }
  if (set("AI_BASE_URL") && !httpUrl.safeParse(str(env, "AI_BASE_URL")).success) {
    bad("AI_BASE_URL", "AI_BASE_URL must start with https:// (or http:// for a model on this machine).");
  }
  for (const k of ["AI_PRICE_IN_PER_M", "AI_PRICE_OUT_PER_M"]) {
    if (set(k) && !(Number(str(env, k)) >= 0)) bad(k, `${k} must be a number (USD per 1M tokens).`);
  }

  // --- Code judge ---
  const judgeUrl = str(env, "JUDGE0_URL");
  if (judgeUrl && !httpUrl.safeParse(judgeUrl).success) bad("JUDGE0_URL", "JUDGE0_URL must be a full http(s):// address.");
  if (prod) {
    if (str(env, "LOGICFORGE_LOCAL_JUDGE") === "1") {
      bad("LOGICFORGE_LOCAL_JUDGE", "LOGICFORGE_LOCAL_JUDGE=1 runs learner code on this server. Remove it and use Judge0 (JUDGE0_URL).");
    }
    if (!judgeUrl) warn("JUDGE0_URL", "JUDGE0_URL is not set, so code questions can't be graded.");
    if (!set("VERCEL") && str(env, "LOGICFORGE_PUBLIC") !== "1") {
      warn("LOGICFORGE_PUBLIC", "Set LOGICFORGE_PUBLIC=1 on a public server so the local code runner can never switch on.");
    }
  }
  if (set("JUDGE0_ML_LANGUAGE_ID") && !nonNegativeInt.safeParse(str(env, "JUDGE0_ML_LANGUAGE_ID")).success) {
    bad("JUDGE0_ML_LANGUAGE_ID", "JUDGE0_ML_LANGUAGE_ID must be a number.");
  }

  // --- Sentry ---
  if (set("SENTRY_AUTH_TOKEN") && !(set("SENTRY_ORG") && set("SENTRY_PROJECT"))) {
    warn("SENTRY_AUTH_TOKEN", "SENTRY_AUTH_TOKEN is set without SENTRY_ORG and SENTRY_PROJECT, so source maps won't upload.");
  }

  // --- Secrets that would reach the browser ---
  for (const k of Object.keys(env)) {
    if (k.startsWith("NEXT_PUBLIC_") && !PUBLIC_ALLOWED.has(k) && /KEY|SECRET|TOKEN|PASSWORD/i.test(k) && set(k)) {
      bad(k, `${k} is sent to every browser. Secrets must not start with NEXT_PUBLIC_.`);
    }
  }

  return out;
}

/**
 * Runs checkEnv. In production any error throws, so a misconfigured deploy fails at startup
 * with every problem listed. Elsewhere problems are printed as warnings.
 */
export function assertEnv(env: Env = process.env, log: Pick<Console, "warn"> = console): EnvProblem[] {
  const problems = checkEnv(env);
  const errors = problems.filter((p) => p.level === "error");
  const warnings = problems.filter((p) => p.level === "warning");
  if (warnings.length) log.warn(`[env] ${warnings.length} warning(s):\n${warnings.map((p) => `  - ${p.message}`).join("\n")}`);
  if (errors.length) {
    throw new Error(
      `LogicForge can't start: ${errors.length} setting(s) need fixing.\n${errors.map((p) => `  - ${p.message}`).join("\n")}\nSee .env.example and docs/DEPLOY.md.`
    );
  }
  return problems;
}
