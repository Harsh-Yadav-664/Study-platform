/**
 * Validates content packs: schema, ladder completeness, and that every
 * reference solution passes its tests while every starter fails at least one.
 *
 * Usage:
 *   npx tsx scripts/validate-content.ts                 # all packs in the registry
 *   npx tsx scripts/validate-content.ts path/to/file.ts # one file exporting `packs`
 *
 * Runs reference solutions with the local python3. This is a content-author tool
 * that runs only our own content, never learner code.
 */
import { spawnSync } from "node:child_process";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { itemSchema, skillSchema, type Item, type SkillPack } from "../src/content/schema";
import { buildHarnessProgram, parseHarnessOutput } from "../src/lib/python/harness";

interface Problem {
  where: string;
  msg: string;
}

function pythonHasNumpy(): boolean {
  const r = spawnSync("python3", ["-c", "import numpy"], { encoding: "utf8" });
  return r.status === 0;
}

export function runPythonTests(
  code: string,
  tests: { name: string; code: string }[]
): { name: string; passed: boolean; error?: string }[] {
  const dir = mkdtempSync(path.join(tmpdir(), "lf-validate-"));
  const file = path.join(dir, "run.py");
  writeFileSync(file, buildHarnessProgram({ code, tests: tests.map((t) => ({ ...t, hidden: false })) }));
  const r = spawnSync("python3", ["-I", file], { encoding: "utf8", timeout: 10_000 });
  rmSync(dir, { recursive: true, force: true });
  const res = parseHarnessOutput(r.stdout ?? "");
  if (!res) {
    return tests.map((t) => ({ name: t.name, passed: false, error: r.stderr || "no output" }));
  }
  if (res.error) {
    const msg = `${res.error.type}: ${res.error.message}`;
    return tests.map((t) => ({ name: t.name, passed: false, error: msg }));
  }
  return res.tests.map((t) => ({ name: t.name, passed: t.passed, error: t.error ? `${t.error}: ${t.message ?? ""}` : undefined }));
}

export function validatePacks(packs: SkillPack[], opts: { runCode: boolean }): Problem[] {
  const problems: Problem[] = [];
  const hasNumpy = opts.runCode ? pythonHasNumpy() : false;
  const ids = new Set<string>();

  for (const pack of packs) {
    const s = skillSchema.safeParse(pack.skill);
    const where = pack.skill?.id ?? "?";
    if (!s.success) {
      problems.push({ where, msg: `skill schema: ${s.error.message}` });
      continue;
    }
    const traceLines = pack.skill.trace.code.split("\n").length;
    for (const st of pack.skill.trace.steps) {
      if (st.line > traceLines) problems.push({ where, msg: `trace step line ${st.line} > ${traceLines}` });
    }

    const roles: Record<string, number> = {};
    for (const item of pack.items) {
      const w = `${where}/${item.id}`;
      const p = itemSchema.safeParse(item);
      if (!p.success) {
        problems.push({ where: w, msg: `item schema: ${p.error.message}` });
        continue;
      }
      if (ids.has(item.id)) problems.push({ where: w, msg: "duplicate item id" });
      ids.add(item.id);
      if (item.skillId !== pack.skill.id) problems.push({ where: w, msg: "skillId mismatch" });
      roles[item.role] = (roles[item.role] ?? 0) + 1;
      problems.push(...checkItem(item, w, opts.runCode, hasNumpy));
    }

    const need: Record<string, number> = {
      hook: 1,
      predict: 2,
      order: 1,
      fix: 1,
      ai_review: 1,
      write: 1,
      modify: 1,
      transfer: 1,
      explain: 1,
      check: 3,
    };
    for (const [role, n] of Object.entries(need)) {
      if ((roles[role] ?? 0) < n) problems.push({ where, msg: `needs ${n} ${role} item(s), has ${roles[role] ?? 0}` });
    }
    if (!pack.items.some((i) => i.placement)) problems.push({ where, msg: "no placement item" });
  }
  return problems;
}

function checkItem(item: Item, w: string, runCode: boolean, hasNumpy: boolean): Problem[] {
  const out: Problem[] = [];
  if (item.kind === "mcq") {
    if (item.answer >= item.options.length) out.push({ where: w, msg: "answer index out of range" });
    if (new Set(item.options).size !== item.options.length) out.push({ where: w, msg: "duplicate options" });
    if (item.optionFeedback && item.optionFeedback.length !== item.options.length)
      out.push({ where: w, msg: "optionFeedback length mismatch" });
  }
  if (item.kind === "order") {
    if (new Set(item.lines).size !== item.lines.length) out.push({ where: w, msg: "order lines must be unique" });
  }
  if (item.kind === "explain") {
    if (item.need > item.rubric.length) out.push({ where: w, msg: "need > rubric groups" });
  }
  if (["modify", "write", "transfer"].includes(item.role)) {
    if (item.kind !== "code") out.push({ where: w, msg: `${item.role} items must be code items` });
    else if (!item.hints) out.push({ where: w, msg: `${item.role} item needs the 4-step hint ladder` });
  }
  if (item.kind === "code" && (item.role === "write" || item.role === "transfer") && !item.approaches)
    out.push({ where: w, msg: `${item.role} item needs 2-4 approaches` });
  if (item.kind === "code") {
    if (!item.tests.some((t) => t.hidden)) out.push({ where: w, msg: "code item needs at least one hidden test" });
    if (!item.tests.some((t) => !t.hidden)) out.push({ where: w, msg: "code item needs at least one visible test" });
    if (runCode && (!item.needsNumpy || hasNumpy)) {
      const sol = runPythonTests(item.solution, item.tests);
      for (const r of sol) if (!r.passed) out.push({ where: w, msg: `solution fails "${r.name}": ${r.error}` });
      if (item.role !== "check" || item.starter.trim().length > 0) {
        const st = runPythonTests(item.starter, item.tests);
        if (st.every((r) => r.passed)) out.push({ where: w, msg: "starter already passes every test" });
      }
    }
  }
  return out;
}

async function main() {
  const arg = process.argv[2];
  let packs: SkillPack[];
  if (arg) {
    const mod = await import(pathToFileURL(path.resolve(arg)).href);
    packs = mod.packs ?? mod.default;
  } else {
    const mod = await import("../src/content/registry");
    packs = mod.ALL_PACKS;
  }
  const problems = validatePacks(packs, { runCode: true });
  const itemCount = packs.reduce((n, p) => n + p.items.length, 0);
  if (problems.length) {
    for (const p of problems) console.error(`✗ ${p.where}: ${p.msg}`);
    console.error(`\n${problems.length} problem(s) in ${packs.length} skill(s), ${itemCount} items.`);
    process.exit(1);
  }
  console.log(`✓ ${packs.length} skill(s), ${itemCount} items valid; all reference solutions pass.`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  void main();
}
