import { headers } from "next/headers";

/** This site's origin as the request reached it, for links people share (certificate verify links). */
export async function siteOrigin(): Promise<string> {
  const fixed = process.env.BETTER_AUTH_URL?.trim();
  if (fixed) return fixed.replace(/\/$/, "");
  const h = await headers();
  const host = h.get("x-forwarded-host") ?? h.get("host") ?? "localhost:3000";
  const proto = h.get("x-forwarded-proto") ?? (/^(localhost|127\.)/.test(host) ? "http" : "https");
  return `${proto}://${host}`;
}
