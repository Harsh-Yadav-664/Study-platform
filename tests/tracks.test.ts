import { describe, expect, it } from "vitest";
import { allTopics, roadmapTracks, topicLang, trackLang } from "@/content/roadmap";
import { TRACKS } from "@/content/tracks";
import { analyzeJd, type JdTopic } from "@/lib/jd";
import { programSource } from "@/server/judge/program";
import { fenceLang } from "@/components/CodeTabs";
import { toPublicCheck } from "@/server/roadmap";

const real: JdTopic[] = allTopics().map((t) => ({ id: t.id, track: t.track, title: t.title, tier: t.tier }));

describe("C++, Java, DSA and competitive programming tracks", () => {
  it("are loaded with their own languages and id prefixes", () => {
    for (const id of ["cpp", "java", "dsa", "cp"] as const) expect(roadmapTracks()).toContain(id);
    expect(trackLang("cpp")).toBe("cpp");
    expect(trackLang("java")).toBe("java");
    expect(trackLang("dsa")).toBe("python");
    expect(trackLang("cp")).toBe("cpp");
    const prefix = { cpp: "cpp-", java: "java-", dsa: "algo-", cp: "cp-" } as const;
    for (const [track, p] of Object.entries(prefix)) {
      for (const t of allTopics(track as keyof typeof prefix)) expect(t.id.startsWith(p)).toBe(true);
    }
  });

  it("marks each public check with the language its code is in", () => {
    const cpp = allTopics("cpp")[0];
    expect(toPublicCheck(`${cpp.id}#c0`, cpp.checks[0]).lang).toBe("cpp");
    expect(topicLang(cpp.id)).toBe("cpp");
    // A C++ check inside the Python-first DSA track keeps its own language.
    const dsa = allTopics("dsa").flatMap((t) => t.checks.map((c, i) => ({ t, c, i }))).find((x) => x.c.lang === "cpp");
    expect(dsa).toBeDefined();
    expect(toPublicCheck(`${dsa!.t.id}#c${dsa!.i}`, dsa!.c).lang).toBe("cpp");
  });

  it("roadmap-only tracks have no skill path to focus on", () => {
    for (const id of ["cpp", "java", "cp"]) expect(TRACKS.find((t) => t.id === id)?.paths).toEqual([]);
  });

  it("job descriptions now map C++, Java, CP, quant and system design to topics", () => {
    const a = analyzeJd("C++17, Java 21 with Spring Boot, Codeforces rating, low latency trading systems, system design, quant brainteasers", real);
    const ids = a.areas.map((x) => x.id);
    for (const id of ["cpp", "java", "spring", "competitive-programming", "low-latency", "system-design", "quant"]) {
      if (!a.pending.some((p) => p.id === id)) expect(ids).toContain(id);
    }
  });
});

describe("running C++ and Java examples", () => {
  it("wraps statements in main the same way the content build does", () => {
    expect(programSource("cpp", "cout << 1;")).toContain("int main() {\n  cout << 1;\n}");
    expect(programSource("cpp", "int main() { return 0; }")).toBe("int main() { return 0; }");
    expect(programSource("java", "System.out.println(1);")).toContain("public static void main(String[] args) throws Exception {");
    const full = "public class A { public static void main(String[] a) {} }";
    expect(programSource("java", full)).toBe(full);
  });

  it("reads fence languages", () => {
    expect(fenceLang("cpp")).toBe("cpp");
    expect(fenceLang("C++")).toBe("cpp");
    expect(fenceLang("java")).toBe("java");
    expect(fenceLang("py")).toBe("python");
    expect(fenceLang("")).toBeNull();
    expect(fenceLang("text")).toBeNull();
  });
});

describe("local C++/Java runner (demo mode only)", async () => {
  const { execSync } = await import("node:child_process");
  const has = (cmd: string) => {
    try {
      execSync(`${cmd} --version`, { stdio: "ignore" });
      return true;
    } catch {
      return false;
    }
  };
  const { runLocalProgram } = await import("@/server/judge/localProgram");
  it.runIf(has("g++"))("compiles and runs C++, reports compile errors, and passes stdin", async () => {
    const ok = await runLocalProgram("cpp", programSource("cpp", "int x; cin >> x; cout << x * 2 << '\\n';"), "21");
    expect(ok).toMatchObject({ stdout: "42\n", exitCode: 0, compileError: false });
    const bad = await runLocalProgram("cpp", programSource("cpp", "int x = ;"), "");
    expect(bad).toMatchObject({ compileError: true });
  }, 60_000);
  it.runIf(has("g++"))("stops a C++ program that never ends", async () => {
    const out = await runLocalProgram("cpp", programSource("cpp", "while (true) {}"), "");
    expect(out).toEqual({ timeout: true });
  }, 60_000);
  it.runIf(has("java"))("runs Java in source-file mode and reports exceptions", async () => {
    const out = await runLocalProgram("java", programSource("java", "System.out.println(1 / 0);"), "");
    expect(out).toMatchObject({ exitCode: 1, compileError: false });
    if ("stderr" in out) expect(out.stderr).toContain("ArithmeticException");
  }, 60_000);
});

describe("the code judge gate", () => {
  it("refuses to run C++ when no judge is configured", async () => {
    const { runProgram } = await import("@/server/judge/program");
    const saved = { ...process.env };
    delete process.env.JUDGE0_URL;
    delete process.env.LOGICFORGE_LOCAL_JUDGE;
    expect(await runProgram("cpp", "cout << 1;", { requestHost: "localhost:3000" })).toEqual({ unavailable: true });
    process.env.LOGICFORGE_LOCAL_JUDGE = "1";
    expect(await runProgram("cpp", "cout << 1;", { requestHost: "example.com" })).toEqual({ unavailable: true });
    process.env = saved;
  });
});
