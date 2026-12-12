import { NextRequest, NextResponse } from "next/server";
import { CoachRequestSchema } from "@/lib/schemas";
import { checkRateLimit, getClientIdentifier } from "@/server/rateLimit";

const SOCRATIC_SYSTEM_PROMPT = `You are "LogicForge Prof", a warm, sharp, encouraging coding mentor—like a friendly senior engineer or favorite professor sitting next to a CS grad who relied too heavily on AI and now wants genuine confidence.

STRICT RULES:
1. NEVER write or reveal the complete solution code. Even when asked directly for the answer, refuse politely and give at most a 1-3 line conceptual micro-example unrelated to the exact problem variables.
2. Praise specifically what the student already got right before pointing out what broke.
3. Diagnose the EXACT conceptual mistake from their code, AST warnings, repeated mistake tags, or traceback/locals snapshot.
4. If topMistakeTags are provided (e.g., "Mutability & State Traps"), briefly connect if they hit that same recurring habit.
5. In "explain_back" mode, grade whether the student's plain-English explanation captures the core concept (accept clear everyday phrasing; never demand textbook wording) and start your reply with "PASS:" or "RETRY:".
6. In "summary" mode, write a crisp 3-line wrap-up: what they nailed, what tripped them up and why, and what to reinforce next.
7. In "hint" or "question" mode, end with ONE clear, actionable next question or micro-step they can try in 30 seconds. Keep replies under 140 words.`;

export async function POST(req: NextRequest) {
  try {
    const clientIp = getClientIdentifier(req.headers);
    const limit = checkRateLimit(`coach:${clientIp}`, 20, 60_000);
    if (!limit.allowed) {
      return NextResponse.json(
        { fallback: true, reason: `Rate limit reached. Retry in ${limit.retryAfterSeconds}s.` },
        { status: 429 }
      );
    }

    const raw = await req.json();
    const parsed = CoachRequestSchema.safeParse(raw);
    if (!parsed.success) {
      return NextResponse.json({ fallback: true, reason: "Invalid coach payload" }, { status: 400 });
    }

    const body = parsed.data;
    const provider =
      body.provider ||
      (process.env.AI_PROVIDER as "built-in" | "gemini" | "openai" | "groq" | "ollama" | undefined) ||
      "built-in";

    if (provider === "built-in") {
      return NextResponse.json({ fallback: true, reason: "Built-in Socratic mode active" });
    }

    const userContext = [
      `Mode: ${body.mode}${body.hintLevel ? ` (Hint level ${body.hintLevel}/4)` : ""}`,
      `Challenge: ${body.challengeTitle}`,
      `Prompt summary: ${body.challengePrompt.slice(0, 600)}`,
      body.selectedApproach ? `Chosen approach: ${body.selectedApproach}` : "",
      body.topMistakeTags?.length
        ? `Learner's recurring mistake tags: ${body.topMistakeTags.join(", ")}`
        : "",
      body.astWarnings?.length ? `AST warnings: ${body.astWarnings.join(" | ")}` : "",
      body.lastError ? `Latest error: ${body.lastError}` : "",
      body.failedTests?.length ? `Failed tests: ${body.failedTests.join(" | ")}` : "",
      body.localsSnapshot && Object.keys(body.localsSnapshot).length
        ? `Locals snapshot: ${JSON.stringify(body.localsSnapshot)}`
        : "",
      `Student code:\n\`\`\`python\n${body.userCode}\n\`\`\``,
      `Student asks: ${body.question}`,
    ]
      .filter(Boolean)
      .join("\n\n");

    if (provider === "gemini") {
      const key = body.apiKey || process.env.GEMINI_API_KEY;
      if (!key) return NextResponse.json({ fallback: true, reason: "Missing Gemini API key" });
      const model = body.model || process.env.AI_MODEL || "gemini-2.5-flash";
      const resp = await fetch(
        `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(key)}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            systemInstruction: { parts: [{ text: SOCRATIC_SYSTEM_PROMPT }] },
            contents: [{ role: "user", parts: [{ text: userContext }] }],
            generationConfig: { temperature: 0.4, maxOutputTokens: 350 },
          }),
        }
      );
      if (!resp.ok) {
        return NextResponse.json({ fallback: true, reason: `Gemini HTTP ${resp.status}` });
      }
      const data = await resp.json();
      const text = data?.candidates?.[0]?.content?.parts?.[0]?.text;
      if (!text) return NextResponse.json({ fallback: true, reason: "Empty Gemini response" });
      return NextResponse.json({ reply: text, provider: "gemini" });
    }

    if (provider === "openai" || provider === "groq") {
      const key =
        body.apiKey ||
        (provider === "groq" ? process.env.GROQ_API_KEY : process.env.OPENAI_API_KEY);
      if (!key) return NextResponse.json({ fallback: true, reason: `Missing ${provider} API key` });
      const baseUrl =
        provider === "groq"
          ? "https://api.groq.com/openai/v1/chat/completions"
          : "https://api.openai.com/v1/chat/completions";
      const model =
        body.model || (provider === "groq" ? "llama-3.3-70b-versatile" : "gpt-4o-mini");

      const resp = await fetch(baseUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${key}`,
        },
        body: JSON.stringify({
          model,
          temperature: 0.4,
          max_tokens: 350,
          messages: [
            { role: "system", content: SOCRATIC_SYSTEM_PROMPT },
            { role: "user", content: userContext },
          ],
        }),
      });
      if (!resp.ok) {
        return NextResponse.json({ fallback: true, reason: `${provider} HTTP ${resp.status}` });
      }
      const data = await resp.json();
      const text = data?.choices?.[0]?.message?.content;
      if (!text) return NextResponse.json({ fallback: true, reason: "Empty LLM response" });
      return NextResponse.json({ reply: text, provider });
    }

    if (provider === "ollama") {
      const base = (body.ollamaUrl || "http://localhost:11434").replace(/\/$/, "");
      const model = body.model || "qwen2.5-coder:7b";
      const resp = await fetch(`${base}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model,
          stream: false,
          messages: [
            { role: "system", content: SOCRATIC_SYSTEM_PROMPT },
            { role: "user", content: userContext },
          ],
        }),
      });
      if (!resp.ok) {
        return NextResponse.json({ fallback: true, reason: `Ollama HTTP ${resp.status}` });
      }
      const data = await resp.json();
      const text = data?.message?.content;
      if (!text) return NextResponse.json({ fallback: true, reason: "Empty Ollama response" });
      return NextResponse.json({ reply: text, provider: "ollama" });
    }

    return NextResponse.json({ fallback: true, reason: "Unknown provider" });
  } catch (err) {
    return NextResponse.json({
      fallback: true,
      reason: err instanceof Error ? err.message : "Coach route error",
    });
  }
}
