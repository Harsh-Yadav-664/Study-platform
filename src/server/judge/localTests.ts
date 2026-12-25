import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { exec } from "./localProgram";
import { TEST_OUTPUT_CAP, TEST_TIME_MS, type ProblemLang, type Runner } from "./tests";

const COMPILE_MS = 60_000;

/** Which Python to run locally: python3 on Linux/macOS, python on Windows, or LOGICFORGE_PYTHON. */
function pythonCmd(): string {
  return process.env.LOGICFORGE_PYTHON || (process.platform === "win32" ? "python" : "python3");
}

/** Local demo only (see runTests): compile once in a throwaway folder, then run each test. */
export async function localRunner(lang: ProblemLang, source: string): Promise<Runner | { crash: string }> {
  const dir = await mkdtemp(path.join(tmpdir(), "lf-tests-"));
  const close = () => rm(dir, { recursive: true, force: true });
  let cmd: string;
  let args: string[];
  let compileError: string | undefined;
  const missing = (r: { code: number; timedOut: boolean; stderr: string }) => r.code === -1 && !r.timedOut && /ENOENT/.test(r.stderr);
  if (lang === "python") {
    await writeFile(path.join(dir, "main.py"), source);
    cmd = pythonCmd();
    args = ["-I", "main.py"];
  } else if (lang === "cpp") {
    await writeFile(path.join(dir, "main.cpp"), source);
    const c = await exec("g++", ["-std=c++20", "-O2", "-o", "main", "main.cpp"], dir, "", COMPILE_MS);
    if (missing(c)) {
      await close();
      return { crash: "g++ is not installed on this computer." };
    }
    if (c.code !== 0) compileError = c.timedOut ? "The compiler took too long." : c.stderr;
    cmd = path.join(dir, "main");
    args = [];
  } else {
    await writeFile(path.join(dir, "Main.java"), source);
    const c = await exec("javac", ["-encoding", "UTF-8", "Main.java"], dir, "", COMPILE_MS);
    if (missing(c)) {
      await close();
      return { crash: "Java (JDK 21+) is not installed on this computer." };
    }
    if (c.code !== 0) compileError = c.timedOut ? "The compiler took too long." : c.stderr;
    cmd = "java";
    args = ["-Xss64m", "-XX:+UseSerialGC", "-cp", ".", "Main"];
  }
  return {
    compileError,
    async run(stdin: string) {
      const t = Date.now();
      const r = await exec(cmd, args, dir, stdin, TEST_TIME_MS[lang], TEST_OUTPUT_CAP);
      if (missing(r)) return { stdout: "", stderr: `JUDGE:${lang === "python" ? "Python 3" : "Java"} is not installed on this computer.`, exitCode: -1, timeout: false, ms: 0 };
      return { stdout: r.stdout, stderr: r.stderr, exitCode: r.code, timeout: r.timedOut, ms: Date.now() - t };
    },
    close,
  };
}
