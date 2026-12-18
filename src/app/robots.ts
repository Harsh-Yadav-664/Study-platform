import type { MetadataRoute } from "next";
import { siteUrl } from "@/server/env";

export const dynamic = "force-dynamic";

/** Signed-in app pages and the API are private; the public pages are listed in the sitemap. */
const PRIVATE = [
  "/api/",
  "/today",
  "/roadmap",
  "/plan",
  "/learn",
  "/practice",
  "/drills",
  "/check",
  "/questions",
  "/review",
  "/mistakes",
  "/map",
  "/progress",
  "/profile",
  "/proof",
  "/prove",
  "/interview",
  "/settings",
  "/tracks",
  "/search",
  "/quiz",
  "/directions",
  "/reset-password",
];

export default function robots(): MetadataRoute.Robots {
  const base = siteUrl();
  return {
    rules: [{ userAgent: "*", allow: "/", disallow: PRIVATE }],
    sitemap: `${base}/sitemap.xml`,
  };
}
