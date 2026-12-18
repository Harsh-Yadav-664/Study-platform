// Prints the sample items the end-to-end check uses (run by scripts/e2e/smoke.py).
import { curriculumFor, getItemsForSkill } from "../../src/content/registry";
import type { Item } from "../../src/content/schema";
import { allTopics, cardId, checkId } from "../../src/content/roadmap";

const skill = curriculumFor("python-foundations")[0];
const items = getItemsForSkill(skill.id);
const mcq = items.find((i): i is Extract<Item, { kind: "mcq" }> => i.kind === "mcq" && i.role !== "check")!;
const code = items.find((i): i is Extract<Item, { kind: "code" }> => i.kind === "code" && i.role === "write")!;
const topic = allTopics()[0];
console.log(
  JSON.stringify({
    skill: skill.id,
    mcq: { id: mcq.id, answer: mcq.answer },
    code: { id: code.id, solution: code.solution, starter: code.starter, hints: code.hints?.length ?? 0, approaches: code.approaches?.length ?? 0 },
    topic: {
      id: topic.id,
      checks: topic.checks.map((c, i) => ({ id: checkId(topic.id, i), kind: c.kind, answer: c.answer, options: c.options.length, why: c.why })),
      card: cardId(topic.id, 0),
    },
  })
);
