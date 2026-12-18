/**
 * Sends mail through Resend's HTTP API (https://resend.com/docs/api-reference/emails/send-email).
 * Only used for password reset. Configure RESEND_API_KEY and EMAIL_FROM; without both, nothing is sent
 * and the "Forgot password?" link stays hidden.
 */

type Env = Record<string, string | undefined>;

export function isEmailConfigured(env: Env = process.env): boolean {
  return Boolean(env.RESEND_API_KEY?.trim() && env.EMAIL_FROM?.trim());
}

export interface Mail {
  to: string;
  subject: string;
  text: string;
  html: string;
}

/** Sends one mail. Throws on failure with a message that never includes the key. */
export async function sendEmail(mail: Mail, opts: { env?: Env; fetchImpl?: typeof fetch } = {}): Promise<void> {
  const env = opts.env ?? process.env;
  const key = env.RESEND_API_KEY?.trim();
  const from = env.EMAIL_FROM?.trim();
  if (!key || !from) throw new Error("Email is not configured (RESEND_API_KEY and EMAIL_FROM).");
  const resp = await (opts.fetchImpl ?? fetch)("https://api.resend.com/emails", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${key}` },
    body: JSON.stringify({ from, to: [mail.to], subject: mail.subject, text: mail.text, html: mail.html }),
    signal: AbortSignal.timeout(10_000),
  });
  if (!resp.ok) {
    let detail = "";
    try {
      const data: unknown = await resp.json();
      if (data && typeof data === "object" && "message" in data && typeof data.message === "string") detail = data.message;
    } catch {
      // not JSON
    }
    throw new Error(`Resend HTTP ${resp.status}${detail ? `: ${detail.split(key).join("[redacted]").slice(0, 200)}` : ""}`);
  }
}

const escapeHtml = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** The password reset mail. Plain, with the link and how long it lasts. */
export function resetPasswordMail(to: string, url: string): Mail {
  const text = [
    "Someone asked to reset the password for your LogicForge account.",
    "",
    `Set a new password here (the link works for 1 hour): ${url}`,
    "",
    "If it wasn't you, ignore this mail. Your password stays the same.",
  ].join("\n");
  const html = `<p>Someone asked to reset the password for your LogicForge account.</p>
<p><a href="${escapeHtml(url)}">Set a new password</a> (the link works for 1 hour).</p>
<p>If it wasn't you, ignore this mail. Your password stays the same.</p>`;
  return { to, subject: "Reset your LogicForge password", text, html };
}
