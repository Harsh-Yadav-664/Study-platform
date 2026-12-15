import { describe, expect, it } from "vitest";
import { allTopics, getTopic } from "@/content/roadmap";
import { analyzeJd, JD_AREAS, JD_MAX_CHARS, planTopicIds, topicsForArea, type JdTopic } from "@/lib/jd";

const real: JdTopic[] = allTopics().map((t) => ({ id: t.id, track: t.track, title: t.title, tier: t.tier }));

const JD = `Senior Python Developer (ML platform)
We build FastAPI microservices and data pipelines. You'll write clean, typed Python (mypy),
test with pytest, and use asyncio for I/O-heavy work. Experience with pandas and scikit-learn,
plus Docker, AWS and SQL (PostgreSQL), is a plus. Strong data structures and algorithms.`;

describe("job description → skill gap", () => {
  it("finds the areas a JD asks for, with the words that matched", () => {
    const a = analyzeJd(JD, real);
    const ids = a.areas.map((x) => x.id);
    for (const id of ["python-core", "web-apis", "testing", "code-quality", "concurrency", "dsa"]) expect(ids).toContain(id);
    expect(a.areas.find((x) => x.id === "web-apis")!.hits).toEqual(expect.arrayContaining(["fastapi", "microservices"]));
  });

  it("lists what isn't taught here instead of pretending", () => {
    const a = analyzeJd(JD, real);
    expect(a.untaught.map((u) => u.id)).toEqual(expect.arrayContaining(["cloud"]));
    // taught since the projects stage: databases from Python, Docker and CI
    expect(a.areas.map((x) => x.id)).toEqual(expect.arrayContaining(["databases", "shipping"]));
    expect(analyzeJd("Kubernetes and Helm", real).untaught.map((u) => u.id)).toContain("containers");
  });

  it("maps every matched area to real topics or practice skills", () => {
    const a = analyzeJd(JD, real);
    for (const m of a.areas) {
      expect(m.topicIds.length + m.skills.length).toBeGreaterThan(0);
      for (const id of m.topicIds) expect(getTopic(id)).toBeDefined();
    }
  });

  it("matches whole words only", () => {
    const a = analyzeJd("We value HTML email templates and a restful mindset in Java.", real);
    expect(a.areas.map((x) => x.id)).not.toContain("ml");
    expect(a.untaught.map((u) => u.id)).toEqual(expect.arrayContaining(["frontend", "other-languages"]));
    // "javascript" must not count as "java" on its own
    const js = analyzeJd("JavaScript only", real);
    expect(js.untaught.find((u) => u.id === "other-languages")).toBeUndefined();
  });

  it("handles symbols like c++ and ci/cd", () => {
    const a = analyzeJd("C++ and CI/CD experience", real);
    expect(a.untaught.map((u) => u.id)).toContain("other-languages");
    expect(a.areas.map((x) => x.id)).toContain("shipping");
  });

  it("puts areas with no built topics in pending, so nothing is silently dropped", () => {
    const pythonOnly = real.filter((t) => t.track === "python");
    const a = analyzeJd("Deep learning with PyTorch", pythonOnly);
    expect(a.pending.map((p) => p.id)).toContain("deep-learning");
    expect(a.areas.map((x) => x.id)).not.toContain("deep-learning");
  });

  it("picks up a track's topics by prefix or title as soon as they exist", () => {
    const fake: JdTopic[] = [
      { id: "ai-dl-backprop", track: "ai-ml", title: "Backpropagation", tier: "interview" },
      { id: "ai-zz-cnn", track: "ai-ml", title: "Convolutional networks", tier: "interview" },
      { id: "ai-zz-other", track: "ai-ml", title: "Something else", tier: "core" },
    ];
    const area = JD_AREAS.find((x) => x.id === "deep-learning")!;
    expect(topicsForArea(area, fake)).toEqual(["ai-dl-backprop", "ai-zz-cnn"]);
  });

  it("builds plan topics without repeats, in area order", () => {
    const ids = planTopicIds(["performance", "dsa"], real);
    expect(new Set(ids).size).toBe(ids.length);
    // performance topics (roadmap order) come before the dsa-only ones
    expect(ids.indexOf("adv-performance")).toBeLessThan(ids.indexOf("std-collections"));
    expect(ids.filter((x) => x === "ds-complexity")).toHaveLength(1);
    expect(planTopicIds(["nope"], real)).toEqual([]);
  });

  it("has a sane length limit and unique area ids", () => {
    expect(JD_MAX_CHARS).toBeGreaterThan(2000);
    expect(new Set(JD_AREAS.map((a) => a.id)).size).toBe(JD_AREAS.length);
  });
});
