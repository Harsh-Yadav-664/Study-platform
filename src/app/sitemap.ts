import type { MetadataRoute } from "next";
import { roadmapTracks } from "@/content/roadmap";
import { siteUrl } from "@/server/env";

export const dynamic = "force-dynamic";

/** Public pages only. The signed-in app is kept out (see robots.ts). */
export default function sitemap(): MetadataRoute.Sitemap {
  const base = siteUrl();
  const syllabus = roadmapTracks().map((t) => (t === "python" ? "/syllabus" : `/syllabus?track=${t}`));
  const pages: { path: string; priority: number }[] = [
    { path: "/", priority: 1 },
    ...syllabus.map((path) => ({ path, priority: 0.8 })),
    { path: "/start", priority: 0.7 },
    { path: "/login", priority: 0.3 },
    { path: "/privacy", priority: 0.2 },
    { path: "/terms", priority: 0.2 },
  ];
  return pages.map((p) => ({ url: `${base}${p.path}`, priority: p.priority }));
}
