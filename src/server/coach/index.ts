import type { Item } from "@/content/schema";
import { askFor, mistakeLabelFor } from "@/lib/diagnosis";
import { ERROR_MEANINGS } from "@/lib/errors";
import { SOCRATIC_SYSTEM_PROMPT } from "./prompts";

export interface CoachInput {
  item: Item;
  code?: string;
  question: string;
  lastError?: { type: string; message: string; line: number | null } | null;
  failedTests?: string[];
  /** Patterns the grader spotted (known tags only); turned into questions, never fixes */
  diagnosis?: { tag: string; line: number | null; detail: string }[];
  mistakeTags: string[];
  hintsSeen: number;
}

export interface CoachReply {
  text: string;
  source: "llm" | "built-in";
  model: string;
  tokensIn?: number;
  tokensOut?: number;
}

export function isLlmConfigured(): boolean {
  const p = process.env.AI_PROVIDER;
  if (p === "gemini") return Boolean(process.env.GEMINI_API_KEY);
  if (p === "openai") return Boolean(process.env.OPENAI_API_KEY);
  if (p === "groq") return Boolean(process.env.GROQ_API_KEY);
  return false;
}

/** The built-in coach: no AI key needed. Socratic, never gives the answer. */
export function builtInCoach(input: CoachInput): CoachReply {
  const parts: string[] = [];
  const q = input.question.toLowerCase();
  const wantsAnswer = /\b(answer|solution|solve it|full code|just tell|write it)\b/.test(q);

  if (wantsAnswer) {
    parts.push("I'll keep to hints, because solving it yourself is what sticks. If you'd rather see it, \"Show the answer\" above is there. Your call.");
  }
  if (input.lastError) {
    const meaning = ERROR_MEANINGS[input.lastError.type];
    const where = input.lastError.line ? ` on line ${input.lastError.line}` : "";
    parts.push(`${input.lastError.type}${where}. ${meaning ?? "Read the last line of the error: it names what went wrong."}`);
  } else if (input.failedTests && input.failedTests.length > 0) {
    parts.push(`Your code runs, but "${input.failedTests[0]}" fails. Take that case's input and walk through your code line by line on paper. Where does it go a different way than you expect?`);
  }
  const spotted = (input.diagnosis ?? []).map((d) => ({ d, ask: askFor(d.tag, d.detail) })).find((x) => x.ask);
  if (spotted) {
    const where = spotted.d.line ? `Look at line ${spotted.d.line}. ` : "";
    parts.push(`${where}${spotted.ask}`);
  }
  const repeat = input.mistakeTags.find((t) => t === input.item.mistakeTag);
  if (repeat) parts.push(`This is the "${repeat.replace(/-/g, " ")}" trap again. It's come up before, so it's worth slowing down here.`);

  const hints = input.item.hints;
  if (hints) {
    const next = hints[Math.min(input.hintsSeen, 1)];
    parts.push(`Question for you: ${hints[0]}`);
    if (input.hintsSeen >= 1 && next !== hints[0]) parts.push(next);
  } else if (parts.length === 0) {
    parts.push("Say in one sentence what the code should do with the first example. Then check if each line moves toward that.");
  }
  return { text: parts.join("\n\n"), source: "built-in", model: "built-in" };
}

function buildContext(input: CoachInput): string {
  return [
    `Exercise (${input.item.role}, level ${input.item.level}): ${input.item.prompt}`,
    input.code ? `Their code:\n\`\`\`python\n${input.code.slice(0, 4000)}\n\`\`\`` : "",
    input.lastError ? `Error: ${input.lastError.type} on line ${input.lastError.line ?? "?"}: ${input.lastError.message}` : "",
    input.failedTests?.length ? `Failed tests: ${input.failedTests.join(", ")}` : "",
    input.diagnosis?.length
      ? `Patterns a code checker spotted (may be wrong; ask about them, don't fix them): ${input.diagnosis
          .map((d) => `${mistakeLabelFor(d.tag)}${d.line ? ` (line ${d.line})` : ""}`)
          .join("; ")}`
      : "",
    input.mistakeTags.length ? `Their recurring mistake tags: ${input.mistakeTags.join(", ")}` : "",
    `They ask: ${input.question.slice(0, 600)}`,
  ]
    .filter(Boolean)
    .join("\n\n");
}

/** Strips anything that looks like a full code block longer than 2 lines (belt and braces). */
export function scrubCode(text: string): string {
  return text.replace(/```[\s\S]*?```/g, (block) => {
    const lines = block.split("\n").length - 2;
    return lines > 2 ? "(code removed: the coach doesn't write solutions)" : block;
  });
}

export async function askCoach(input: CoachInput): Promise<CoachReply> {
  if (!isLlmConfigured()) return builtInCoach(input);
  const provider = process.env.AI_PROVIDER!;
  const context = buildContext(input);
  try {
    if (provider === "gemini") {
      const model = process.env.AI_MODEL || "gemini-2.5-flash";
      const resp = await fetch(
        `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json", "x-goog-api-key": process.env.GEMINI_API_KEY! },
          body: JSON.stringify({
            systemInstruction: { parts: [{ text: SOCRATIC_SYSTEM_PROMPT }] },
            contents: [{ role: "user", parts: [{ text: context }] }],
            generationConfig: { temperature: 0.4, maxOutputTokens: 350 },
          }),
          signal: AbortSignal.timeout(20_000),
        }
      );
      if (!resp.ok) return builtInCoach(input);
      const data = await resp.json();
      const text = data?.candidates?.[0]?.content?.parts?.[0]?.text as string | undefined;
      if (!text) return builtInCoach(input);
      return {
        text: scrubCode(text),
        source: "llm",
        model,
        tokensIn: Number(data?.usageMetadata?.promptTokenCount ?? 0),
        tokensOut: Number(data?.usageMetadata?.candidatesTokenCount ?? 0),
      };
    }
    const isGroq = provider === "groq";
    const model = process.env.AI_MODEL || (isGroq ? "llama-3.3-70b-versatile" : "gpt-4o-mini");
    const resp = await fetch(
      isGroq ? "https://api.groq.com/openai/v1/chat/completions" : "https://api.openai.com/v1/chat/completions",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${isGroq ? process.env.GROQ_API_KEY : process.env.OPENAI_API_KEY}`,
        },
        body: JSON.stringify({
          model,
          temperature: 0.4,
          max_tokens: 350,
          messages: [
            { role: "system", content: SOCRATIC_SYSTEM_PROMPT },
            { role: "user", content: context },
          ],
        }),
        signal: AbortSignal.timeout(20_000),
      }
    );
    if (!resp.ok) return builtInCoach(input);
    const data = await resp.json();
    const text = data?.choices?.[0]?.message?.content as string | undefined;
    if (!text) return builtInCoach(input);
    return {
      text: scrubCode(text),
      source: "llm",
      model,
      tokensIn: Number(data?.usage?.prompt_tokens ?? 0),
      tokensOut: Number(data?.usage?.completion_tokens ?? 0),
    };
  } catch {
    return builtInCoach(input);
  }
}
