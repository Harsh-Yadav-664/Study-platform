import { execSync } from "node:child_process";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { getCases, getProblem, getSolution } from "@/content/problems";
import { runTests } from "@/server/judge/tests";

const has = (cmd: string) => {
  try {
    execSync(cmd, { stdio: "ignore" });
    return true;
  } catch {
    return false;
  }
};
const ready = has("g++ --version") && has("javac -version") && has("python3 --version");

// The local judge grades the reference solutions as accepted and the starters as wrong.
describe.skipIf(!ready)("problem judge (local)", () => {
  const before = { ...process.env };
  beforeAll(() => {
    process.env.LOGICFORGE_LOCAL_JUDGE = "1";
    delete process.env.JUDGE0_URL;
    delete process.env.VERCEL;
    delete process.env.LOGICFORGE_PUBLIC;
  });
  afterAll(() => {
    process.env = before;
  });

  for (const lang of ["python", "cpp", "java"] as const) {
    it(`accepts the ${lang} reference and rejects the ${lang} starter`, async () => {
      const p = getProblem("pair-with-target")!;
      const cases = await getCases(p.id);
      const good = await runTests(lang, getSolution(p.id)!.solution[lang], cases, { compare: p.compare, requestHost: "127.0.0.1:3000" });
      expect(good).toMatchObject({ verdict: "accepted", passed: cases.length });
      const bad = await runTests(lang, p.starter[lang], cases, { compare: p.compare, requestHost: "127.0.0.1:3000" });
      expect(bad).toMatchObject({ verdict: "wrong", passed: 0, failedAt: 0 });
    }, 60_000);
  }

  it("reports compile errors and refuses requests that aren't to this machine", async () => {
    const p = getProblem("pair-with-target")!;
    const cases = await getCases(p.id);
    const broken = await runTests("cpp", "int main( {", cases, { compare: "tokens", requestHost: "127.0.0.1" });
    expect(broken).toMatchObject({ verdict: "compile" });
    const remote = await runTests("python", "print(1)", cases, { compare: "tokens", requestHost: "example.com" });
    expect(remote).toEqual({ unavailable: true });
  }, 60_000);
});
