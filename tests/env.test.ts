import { describe, expect, it, vi } from "vitest";
import { assertEnv, checkEnv, isProductionDeploy, siteUrl } from "@/server/env";

const GOOD_PROD = {
  NODE_ENV: "production",
  DATABASE_URL: "postgresql://user:pass@ep-x.neon.tech/logicforge?sslmode=require",
  BETTER_AUTH_SECRET: "a".repeat(44),
  BETTER_AUTH_URL: "https://logicforge.example.com",
  JUDGE0_URL: "https://judge.example.com",
  LOGICFORGE_PUBLIC: "1",
};

const keys = (env: Record<string, string>, level?: "error" | "warning") =>
  checkEnv(env)
    .filter((p) => !level || p.level === level)
    .map((p) => p.key);

describe("checkEnv in production", () => {
  it("passes a complete setup", () => {
    expect(checkEnv(GOOD_PROD)).toEqual([]);
  });

  it("names each missing required variable", () => {
    const errors = keys({ NODE_ENV: "production" }, "error");
    expect(errors).toEqual(expect.arrayContaining(["DATABASE_URL", "BETTER_AUTH_SECRET", "BETTER_AUTH_URL"]));
    const msgs = checkEnv({ NODE_ENV: "production" }).map((p) => p.message).join("\n");
    expect(msgs).toMatch(/DATABASE_URL is required/);
  });

  it("rejects a short secret, an http or localhost auth URL, and a non-Postgres database URL", () => {
    expect(keys({ ...GOOD_PROD, BETTER_AUTH_SECRET: "short" }, "error")).toContain("BETTER_AUTH_SECRET");
    expect(keys({ ...GOOD_PROD, BETTER_AUTH_URL: "http://logicforge.example.com" }, "error")).toContain("BETTER_AUTH_URL");
    expect(keys({ ...GOOD_PROD, BETTER_AUTH_URL: "https://localhost:3000" }, "error")).toContain("BETTER_AUTH_URL");
    expect(keys({ ...GOOD_PROD, DATABASE_URL: "mysql://x@y/z" }, "error")).toContain("DATABASE_URL");
  });

  it("catches half-done optional setup", () => {
    expect(keys({ ...GOOD_PROD, GOOGLE_CLIENT_ID: "id" }, "error")).toContain("GOOGLE_CLIENT_ID");
    expect(keys({ ...GOOD_PROD, AI_PROVIDER: "gemini" }, "error")).toContain("AI_PROVIDER");
    expect(keys({ ...GOOD_PROD, AI_PROVIDER: "gemini", AI_API_KEY: "k".repeat(39) }, "error")).toEqual([]);
    expect(keys({ ...GOOD_PROD, RESEND_API_KEY: "re_x" }, "error")).toContain("RESEND_API_KEY");
    expect(keys({ ...GOOD_PROD, RESEND_API_KEY: "re_x", EMAIL_FROM: "LogicForge <hi@example.com>" }, "error")).toEqual([]);
    expect(keys({ ...GOOD_PROD, AI_DAILY_LIMIT: "-3" }, "error")).toContain("AI_DAILY_LIMIT");
    expect(keys({ ...GOOD_PROD, LOGICFORGE_LOCAL_JUDGE: "1" }, "error")).toContain("LOGICFORGE_LOCAL_JUDGE");
    expect(keys({ ...GOOD_PROD, NEXT_PUBLIC_AI_API_KEY: "x" }, "error")).toContain("NEXT_PUBLIC_AI_API_KEY");
  });

  it("only warns about optional gaps", () => {
    const env = { ...GOOD_PROD, JUDGE0_URL: "", LOGICFORGE_PUBLIC: "" };
    expect(keys(env, "error")).toEqual([]);
    expect(keys(env, "warning")).toEqual(expect.arrayContaining(["JUDGE0_URL", "LOGICFORGE_PUBLIC"]));
  });

  it("assertEnv throws one message that lists every problem", () => {
    expect(() => assertEnv({ NODE_ENV: "production" }, { warn: () => undefined })).toThrow(/DATABASE_URL[\s\S]*BETTER_AUTH_SECRET[\s\S]*BETTER_AUTH_URL/);
    expect(() => assertEnv(GOOD_PROD, { warn: () => undefined })).not.toThrow();
  });

  it("never prints a value", () => {
    const secret = "postgresql://user:SuperSecretPw@host/db";
    const env = { ...GOOD_PROD, DATABASE_URL: secret.replace("postgresql", "mysql"), BETTER_AUTH_SECRET: "tooShortSecret" };
    const text = checkEnv(env).map((p) => p.message).join("\n");
    expect(text).not.toContain("SuperSecretPw");
    expect(text).not.toContain("tooShortSecret");
  });
});

describe("checkEnv outside production", () => {
  it("the local demo and dev need nothing", () => {
    expect(checkEnv({ NODE_ENV: "development" })).toEqual([]);
    expect(checkEnv({ NODE_ENV: "production", LOGICFORGE_LOCAL_DEMO: "1", LOGICFORGE_LOCAL_JUDGE: "1" })).toEqual([]);
  });

  it("turns problems into warnings, so dev never stops", () => {
    const env = { NODE_ENV: "development", GOOGLE_CLIENT_ID: "id", AI_PROVIDER: "groq", BETTER_AUTH_SECRET: "short" };
    const problems = checkEnv(env);
    expect(problems.length).toBeGreaterThanOrEqual(3);
    expect(problems.every((p) => p.level === "warning")).toBe(true);
    const warn = vi.fn();
    expect(() => assertEnv(env, { warn })).not.toThrow();
    expect(warn).toHaveBeenCalledOnce();
  });

  it("asks for a secret when a real database is used locally", () => {
    expect(keys({ NODE_ENV: "development", DATABASE_URL: "postgres://localhost/lf" })).toContain("BETTER_AUTH_SECRET");
  });
});

describe("helpers", () => {
  it("knows a real deploy from the local demo", () => {
    expect(isProductionDeploy({ NODE_ENV: "production" })).toBe(true);
    expect(isProductionDeploy({ NODE_ENV: "production", LOGICFORGE_LOCAL_DEMO: "1" })).toBe(false);
    expect(isProductionDeploy({ NODE_ENV: "development" })).toBe(false);
  });

  it("picks the site URL", () => {
    expect(siteUrl({})).toBe("http://localhost:3000");
    expect(siteUrl({ BETTER_AUTH_URL: "https://a.example/" })).toBe("https://a.example");
    expect(siteUrl({ BETTER_AUTH_URL: "https://a.example", NEXT_PUBLIC_SITE_URL: "https://www.b.example" })).toBe("https://www.b.example");
  });
});
