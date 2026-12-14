import { afterEach, describe, expect, it, vi } from "vitest";
import { ALL_PACKS } from "@/content/registry";
import type { Item } from "@/content/schema";
import { toPublicItem } from "@/server/content/public";
import { gradeExplain, gradeItem } from "@/server/grading";

const items = ALL_PACKS.flatMap((p) => p.items);
const first = <K extends Item["kind"]>(kind: K) => items.find((i) => i.kind === kind) as Extract<Item, { kind: K }>;

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("grading", () => {
  it("grades multiple choice and reveals the right option", async () => {
    const mcq = first("mcq");
    expect((await gradeItem(mcq, { kind: "mcq", choice: mcq.answer })).correct).toBe(true);
    const wrong = await gradeItem(mcq, { kind: "mcq", choice: (mcq.answer + 1) % mcq.options.length });
    expect(wrong.correct).toBe(false);
    expect(wrong.correctChoice).toBe(mcq.answer);
  });

  it("grades line ordering by the ids the browser received", async () => {
    const order = first("order");
    const pub = toPublicItem(order);
    if (pub.kind !== "order") throw new Error("kind");
    const right = order.lines.map((text) => pub.lines.find((l) => l.text === text)!.id);
    expect((await gradeItem(order, { kind: "order", ids: right })).correct).toBe(true);
    expect((await gradeItem(order, { kind: "order", ids: pub.lines.map((l) => l.id) })).correct).toBe(false);
  });

  it("grades explanations against the rubric and needs a real sentence", () => {
    expect(gradeExplain([["loop"], ["each item", "every item"]], 2, "A loop goes over each item in the list.").correct).toBe(true);
    expect(gradeExplain([["loop"], ["each item"]], 2, "loop each item").correct).toBe(false);
    expect(gradeExplain([["loop"], ["each item"]], 2, "It just prints the list out.").correct).toBe(false);
  });

  it("every explain item's sample answer passes its own rubric", () => {
    for (const i of items) if (i.kind === "explain") expect(gradeExplain(i.rubric, i.need, i.sample).correct, i.id).toBe(true);
  });

  it("refuses to run code when no judge is configured", async () => {
    vi.stubEnv("JUDGE0_URL", "");
    vi.stubEnv("LOGICFORGE_LOCAL_JUDGE", "");
    const code = first("code");
    const r = await gradeItem(code, { kind: "code", code: code.solution }, { requestHost: "localhost:3000" });
    expect(r.correct).toBe(false);
    expect(r.judge).toBe("unavailable");
  });

  it("refuses the local judge for a non-local host or a public deployment", async () => {
    vi.stubEnv("JUDGE0_URL", "");
    vi.stubEnv("LOGICFORGE_LOCAL_JUDGE", "1");
    const code = first("code");
    expect((await gradeItem(code, { kind: "code", code: code.solution }, { requestHost: "evil.example.com" })).judge).toBe("unavailable");
    vi.stubEnv("LOGICFORGE_PUBLIC", "1");
    expect((await gradeItem(code, { kind: "code", code: code.solution }, { requestHost: "localhost" })).judge).toBe("unavailable");
  });

  it("rejects an answer of the wrong kind", async () => {
    await expect(gradeItem(first("mcq"), { kind: "text" } as never)).rejects.toThrow();
  });
});

describe("local Pyodide judge", () => {
  it("passes a reference solution, fails the starter, and hides hidden test details", async () => {
    vi.stubEnv("JUDGE0_URL", "");
    vi.stubEnv("LOGICFORGE_LOCAL_JUDGE", "1");
    const code = items.find((i) => i.kind === "code" && !i.needsNumpy && i.tests.some((t) => t.hidden)) as Extract<Item, { kind: "code" }>;
    const ok = await gradeItem(code, { kind: "code", code: code.solution }, { requestHost: "127.0.0.1:3000" });
    expect(ok.judge).toBeUndefined();
    expect(ok.correct).toBe(true);
    const bad = await gradeItem(code, { kind: "code", code: code.starter }, { requestHost: "127.0.0.1:3000" });
    expect(bad.correct).toBe(false);
    for (const t of bad.tests ?? []) if (t.hidden) expect(t.message).toBeUndefined();
  }, 90_000);

  it("stops a loop that never ends and blocks the host bridge", async () => {
    vi.stubEnv("JUDGE0_URL", "");
    vi.stubEnv("LOGICFORGE_LOCAL_JUDGE", "1");
    const code = items.find((i) => i.kind === "code" && !i.needsNumpy) as Extract<Item, { kind: "code" }>;
    const loop = await gradeItem(code, { kind: "code", code: "while True:\n    pass\n" }, { requestHost: "localhost" });
    expect(loop.judge).toBe("timeout");
    expect(loop.mistakeTags).toContain("infinite-loop");
    const escape = await gradeItem(code, { kind: "code", code: "import js\n" }, { requestHost: "localhost" });
    expect(escape.correct).toBe(false);
    expect(escape.error?.type).toBe("ModuleNotFoundError");
  }, 90_000);
});
