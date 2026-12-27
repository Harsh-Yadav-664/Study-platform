import type { NextConfig } from "next";
import { withSentryConfig } from "@sentry/nextjs/config";

const isProd = process.env.NODE_ENV === "production" && process.env.LOGICFORGE_LOCAL_DEMO !== "1";
const isDev = process.env.NODE_ENV !== "production";

/**
 * Content-Security-Policy, report-only for now: browsers log what it would block but block nothing.
 * It lists what the app really loads: Pyodide and Monaco from cdn.jsdelivr.net, YouTube's
 * privacy-enhanced player, and Sentry when enabled. Enforce it (rename the header) once a
 * week of real use shows no reports.
 */
const csp = [
  "default-src 'self'",
  // Next.js inlines small scripts; Pyodide compiles WebAssembly; dev mode needs eval for hot reload.
  `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'${isDev ? " 'unsafe-eval'" : ""} https://cdn.jsdelivr.net`,
  "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net",
  "font-src 'self' data: https://cdn.jsdelivr.net",
  "img-src 'self' data: blob:",
  "media-src 'self' blob:",
  "connect-src 'self' https://cdn.jsdelivr.net https://*.ingest.sentry.io https://*.ingest.us.sentry.io https://*.ingest.de.sentry.io",
  "worker-src 'self' blob:",
  "frame-src https://www.youtube-nocookie.com",
  "frame-ancestors 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
].join("; ");

const securityHeaders = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "X-Frame-Options", value: "SAMEORIGIN" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
  { key: "Content-Security-Policy-Report-Only", value: csp },
  ...(isProd ? [{ key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains" }] : []),
];

const nextConfig: NextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  // Pyodide and PGlite load WASM from their own package folders, so they must not be bundled.
  serverExternalPackages: ["pyodide", "@electric-sql/pglite"],
  // The problem bank's hidden tests are read from disk when a solution is graded.
  outputFileTracingIncludes: { "/**/*": ["./src/content/problems/cases/*.json.gz"] },
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
};

export default withSentryConfig(nextConfig, {
  silent: true,
  org: process.env.SENTRY_ORG,
  project: process.env.SENTRY_PROJECT,
  sourcemaps: {
    disable: !process.env.SENTRY_AUTH_TOKEN,
  },
});
