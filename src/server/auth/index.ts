import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { nextCookies } from "better-auth/next-js";
import { anonymous } from "better-auth/plugins";
import { headers } from "next/headers";
import { getDb } from "@/server/db";
import { isEmailConfigured, resetPasswordMail, sendEmail } from "@/server/email";
import { getServerSecret } from "@/server/secret";
import { schema } from "@/server/db/schema";

export function isGoogleOAuthConfigured(): boolean {
  return Boolean(process.env.GOOGLE_CLIENT_ID?.trim() && process.env.GOOGLE_CLIENT_SECRET?.trim());
}

const GUEST_EMAIL_DOMAIN = "guest.logicforge.local";

async function createAuthInstance() {
  const db = await getDb();
  return betterAuth({
    secret: getServerSecret(),
    baseURL: process.env.BETTER_AUTH_URL || "http://localhost:3000",
    database: drizzleAdapter(db, { provider: "pg", schema }),
    emailAndPassword: {
      enabled: true,
      minPasswordLength: 8,
      // Password reset by email, only when RESEND_API_KEY and EMAIL_FROM are set.
      ...(isEmailConfigured()
        ? {
            revokeSessionsOnPasswordReset: true,
            sendResetPassword: async ({ user, url }: { user: { email: string }; url: string }) => {
              if (user.email.endsWith(`@${GUEST_EMAIL_DOMAIN}`)) return; // guests have no real inbox
              try {
                await sendEmail(resetPasswordMail(user.email, url));
              } catch (err) {
                console.error("[email] reset mail failed:", err instanceof Error ? err.message : "unknown error");
              }
            },
          }
        : {}),
    },
    socialProviders: isGoogleOAuthConfigured()
      ? {
          google: {
            clientId: process.env.GOOGLE_CLIENT_ID!,
            clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
          },
        }
      : {},
    plugins: [
      // "Start without an account": a guest user that can later be linked to email or Google
      // without losing progress.
      anonymous({
        emailDomainName: GUEST_EMAIL_DOMAIN,
        onLinkAccount: async ({ anonymousUser, newUser }) => {
          const { moveLearnerData } = await import("@/server/learner/store");
          await moveLearnerData(anonymousUser.user.id, newUser.user.id);
        },
      }),
      nextCookies(),
    ],
  });
}

type Auth = Awaited<ReturnType<typeof createAuthInstance>>;
const globalForAuth = globalThis as unknown as { __lfAuth?: Promise<Auth> };

export function getAuth(): Promise<Auth> {
  if (!globalForAuth.__lfAuth) {
    globalForAuth.__lfAuth = createAuthInstance().catch((err) => {
      globalForAuth.__lfAuth = undefined;
      throw err;
    });
  }
  return globalForAuth.__lfAuth;
}

export async function getServerSession() {
  try {
    const auth = await getAuth();
    return await auth.api.getSession({ headers: await headers() });
  } catch (err) {
    console.error("[auth] session lookup failed", err);
    return null;
  }
}
