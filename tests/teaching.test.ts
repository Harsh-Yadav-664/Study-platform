import { describe, expect, it } from "vitest";
import { allTopics, checkId, getTopic, roadmapTracks } from "@/content/roadmap";
import { topicUse } from "@/content/uses";
import { en } from "@/lib/i18n/en";
import { hi } from "@/lib/i18n/hi";
import { teachingEn, teachingHi } from "@/lib/i18n/teaching";
import { buildExplainPrompt, buildTeachbackPrompt, explainSystemPrompt, parseTeachback } from "@/server/coach/teachPrompt";
import { coachSystemPrompt } from "@/server/coach/prompts";
import { effectiveReviews, recallDue } from "@/server/learner/studyPlan";
import {
  builtInExplanation,
  EXPLAIN_STYLES,
  isStuck,
  nextStyle,
  pickFollowUp,
  pickWorked,
  provenStyle,
  rankStyles,
  styleStats,
  teachbackPassed,
  trapLine,
  type BuiltInWords,
} from "@/server/learner/teaching";

const words = Object.fromEntries(
  Object.entries(teachingEn)
    .filter(([k]) => k.startsWith("teach.bi."))
    .map(([k, v]) => [k.slice("teach.bi.".length), v])
) as unknown as BuiltInWords;

describe("which way to explain next", () => {
  it("starts from the default order for a new learner", () => {
    const stats = styleStats([]);
    expect(rankStyles(stats)).toEqual([...EXPLAIN_STYLES]);
    expect(nextStyle(stats, [])).toBe("simpler");
  });

  it("leads with what has clicked for this learner", () => {
    const stats = styleStats([
      { style: "steps", clicked: true },
      { style: "steps", clicked: true },
      { style: "simpler", clicked: false },
      { style: "picture", clicked: null },
    ]);
    expect(rankStyles(stats)[0]).toBe("steps");
    expect(provenStyle(stats)?.style).toBe("steps");
    expect(nextStyle(stats, [])).toBe("steps");
  });

  it("never repeats a way already tried on this topic until every way has been tried", () => {
    const stats = styleStats([{ style: "steps", clicked: true }]);
    expect(nextStyle(stats, ["steps"])).not.toBe("steps");
    expect(nextStyle(stats, [...EXPLAIN_STYLES])).toBe("steps");
  });

  it("one lucky try isn't proof", () => {
    expect(provenStyle(styleStats([{ style: "real", clicked: true }]))).toBeNull();
  });

  it("ignores unknown styles and unrated explanations", () => {
    const stats = styleStats([
      { style: "nonsense", clicked: true },
      { style: "basics", clicked: null },
    ]);
    expect(stats.every((s) => s.tried === 0)).toBe(true);
  });

  it("calls a learner stuck after two 'still not' answers", () => {
    expect(isStuck(1)).toBe(false);
    expect(isStuck(2)).toBe(true);
  });
});

describe("built-in explanations (no AI)", () => {
  const topic = getTopic("basics-numbers") ?? allTopics("python")[0];
  const checks = topic.checks.map((c, i) => ({ ...c, id: checkId(topic.id, i) }));

  it("gives a real explanation in every style, different from style to style", () => {
    const outs = EXPLAIN_STYLES.map((style) => {
      const w = pickWorked(style, checks, []);
      return builtInExplanation({
        style,
        title: topic.title,
        brief: topic.brief,
        deep: topic.deep,
        covers: topic.covers,
        point: 0,
        hook: topic.hook ?? null,
        cards: topic.interview,
        uses: topicUse(topic.id),
        before: [],
        worked: w ? { kind: w.kind, prompt: w.prompt, code: w.code ?? null, answer: w.options[w.answer], why: w.why, lang: "python" } : null,
        words,
      });
    });
    for (const o of outs) expect(o.length).toBeGreaterThan(40);
    expect(new Set(outs).size).toBe(outs.length);
    expect(outs[0]).toContain(topic.covers[0]);
  });

  it("never uses a question from this visit's quick check as the worked example or follow-up", () => {
    const exclude = checks.slice(0, 3).map((c) => c.id);
    for (const style of EXPLAIN_STYLES) {
      const w = pickWorked(style, checks, exclude);
      if (w) expect(exclude).not.toContain(w.id);
    }
    const f = pickFollowUp(checks, exclude);
    if (f) {
      expect(exclude).not.toContain(f.id);
      expect(f.kind).not.toBe("order");
    }
  });

  it("focuses on the picked point instead of repeating the whole notes", () => {
    const dicts = getTopic("ds-dicts")!;
    const i = dicts.covers.findIndex((c) => c.includes("KeyError"));
    const out = builtInExplanation({
      style: "simpler",
      title: dicts.title,
      brief: dicts.brief,
      deep: dicts.deep,
      covers: dicts.covers,
      point: i,
      hook: dicts.hook ?? null,
      cards: dicts.interview,
      uses: null,
      before: [],
      worked: null,
      words,
    });
    expect(out).toMatch(/KeyError/);
    expect(out).toContain(words.fromDeep);
    // Not every bullet of the brief: only the ones about this point.
    const bullets = dicts.brief.split("\n").filter((l) => l.trim().startsWith("-")).length;
    expect(out.split("\n").filter((l) => l.trim().startsWith("- ")).length).toBeLessThan(bullets);
  });

  it("finds the trap line in English and Hindi briefs", () => {
    expect(trapLine("- a\n- **Trap:** `int(2.9)` is 2.")).toContain("int(2.9)");
    expect(trapLine("- क\n- **Trap (आम गलती):** ध्यान दें")).toContain("ध्यान दें");
    expect(trapLine("- nothing here")).toBeNull();
  });

  it("points back to earlier topics with links when going back to basics", () => {
    const out = builtInExplanation({
      style: "basics",
      title: "x",
      brief: "- a fact",
      deep: "",
      covers: ["a", "b", "c"],
      point: null,
      hook: null,
      cards: [],
      uses: null,
      before: [{ id: "basics-values", title: "Values", remember: "Everything is an object." }],
      worked: null,
      words,
    });
    expect(out).toContain("](/roadmap/basics-values)");
  });
});

describe("teach it back", () => {
  it("parses the marker's JSON, 1-based to 0-based, and drops out-of-range points", () => {
    const r = parseTeachback('Here: {"covered":[1,2,9],"wrong":[3],"feedback":"Good start. Point 3 is backwards."}', 4);
    expect(r).toEqual({ covered: [0, 1], wrong: [2], feedback: "Good start. Point 3 is backwards." });
  });

  it("a point can't be both covered and wrong", () => {
    expect(parseTeachback('{"covered":[1,2],"wrong":[2],"feedback":"ok"}', 3)?.covered).toEqual([0]);
  });

  it("rejects replies it can't read", () => {
    expect(parseTeachback("no json here", 3)).toBeNull();
    expect(parseTeachback('{"covered":[1]}', 3)).toBeNull();
  });

  it("passes at 60% of the points", () => {
    expect(teachbackPassed(3, 5)).toBe(true);
    expect(teachbackPassed(2, 5)).toBe(false);
    expect(teachbackPassed(0, 0)).toBe(false);
  });

  it("puts the topic's points and the learner's words in the prompt", () => {
    const p = buildTeachbackPrompt("Dicts", ["keys are unique", "lookup is fast"], "Lookup by key is instant.", "a dict maps keys to values and finding by key is quick");
    expect(p).toContain("1. keys are unique");
    expect(p).toContain("finding by key is quick");
  });
});

describe("AI explain prompt", () => {
  it("is grounded in the notes and asks for a different angle than the ones tried", () => {
    const p = buildExplainPrompt({
      title: "Dicts",
      covers: ["keys are unique", "lookup is fast", "order is insertion order"],
      brief: "- brief notes",
      deep: "deep notes",
      hook: null,
      style: "picture",
      point: 1,
      confusion: "why is it fast?",
      tried: ["simpler"],
      worksForThem: ["steps"],
      before: ["Lists"],
    });
    expect(p).toContain("brief notes");
    expect(p).toContain("stuck on this point: lookup is fast");
    expect(p).toContain("didn't land: simpler");
    expect(p).toContain("everyday picture");
    expect(explainSystemPrompt("en")).toMatch(/DIFFERENT angle/);
    expect(explainSystemPrompt("hi")).toContain("आपकी बारी");
  });

  it("the coach now explains the idea when the learner says they don't get it", () => {
    expect(coachSystemPrompt("en")).toMatch(/don't understand the idea/);
  });
});

describe("shaky topics come back sooner", () => {
  it("steps the spacing back by one while shaky", () => {
    expect(effectiveReviews(3, 0)).toBe(3);
    expect(effectiveReviews(3, 2)).toBe(2);
    expect(effectiveReviews(0, 5)).toBe(0);
  });

  it("a shaky topic is due before a settled one with the same history", () => {
    const done = new Date("2026-01-01T10:00:00Z");
    const last = new Date("2026-01-05T10:00:00Z");
    const base = { completedAt: done, lastReviewAt: last, reviewCount: 3 };
    const deadline = new Date("2026-04-01T00:00:00Z");
    const when = new Date("2026-01-20T10:00:00Z");
    expect(recallDue({ ...base, shaky: 0 }, deadline, when)).toBe(false);
    expect(recallDue({ ...base, shaky: 1 }, deadline, when)).toBe(true);
  });
});

describe("real-life use content", () => {
  it("every topic in every track has where-you'll-use-it and a try-it task", () => {
    for (const track of roadmapTracks()) {
      for (const t of allTopics(track)) {
        const u = topicUse(t.id);
        expect(u, t.id).not.toBeNull();
        expect(u!.where.length).toBeGreaterThanOrEqual(2);
        expect(u!.tryIt.length).toBeGreaterThan(15);
      }
    }
  });
});

describe("strings", () => {
  it("every teaching string has a Hindi version and both dictionaries carry them", () => {
    for (const k of Object.keys(teachingEn) as (keyof typeof teachingEn)[]) {
      expect(teachingHi[k], k).toBeTruthy();
      expect(en[k]).toBe(teachingEn[k]);
      expect(hi[k]).toBe(teachingHi[k]);
    }
  });
});
