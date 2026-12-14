import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { nextCookies } from "better-auth/next-js";
import { headers } from "next/headers";
import { getDb, isDatabaseConfigured } from "@/server/db";
import { schema } from "@/server/db/schema";

export function isGoogleOAuthConfigured(): boolean {
  return Boolean(
    process.env.GOOGLE_CLIENT_ID?.trim() &&
      process.env.GOOGLE_CLIENT_SECRET?.trim()
  );
}

export function isAuthConfigured(): boolean {
  return (
    isDatabaseConfigured() &&
    isGoogleOAuthConfigured() &&
    Boolean(process.env.BETTER_AUTH_SECRET?.trim())
  );
}

function createAuthInstance() {
  const secret = process.env.BETTER_AUTH_SECRET?.trim();
  if (!secret) {
    throw new Error("BETTER_AUTH_SECRET is not configured in server environment.");
  }

  return betterAuth({
    secret,
    baseURL: process.env.BETTER_AUTH_URL || "http://localhost:3000",
    database: drizzleAdapter(getDb(), {
      provider: "pg",
      schema,
    }),
    socialProviders: isGoogleOAuthConfigured()
      ? {
          google: {
            clientId: process.env.GOOGLE_CLIENT_ID!,
            clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
          },
        }
      : {},
    plugins: [nextCookies()],
  });
}

let cachedAuth: ReturnType<typeof createAuthInstance> | null = null;

export function getAuth() {
  if (!cachedAuth) {
    cachedAuth = createAuthInstance();
  }
  return cachedAuth;
}

export async function getServerSession() {
  if (!isDatabaseConfigured() || !process.env.BETTER_AUTH_SECRET?.trim()) {
    return null;
  }
  try {
    const hdrs = await headers();
    const res = await getAuth().api.getSession({ headers: hdrs });
    return res;
  } catch {
    return null;
  }
}
