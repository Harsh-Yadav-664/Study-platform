import { NextRequest, NextResponse } from "next/server";

interface CoachPayload {
  provider?: "built-in" | "gemini" | "openai" | "groq" | "ollama";
  apiKey?: string;
  model?: string;
  ollamaUrl?: string;
  challengeTitle: string;
  challengePrompt: string;
  userCode: string;
  question: string;
  selectedApproach?: string;
  lastError?: string;
  astWarnings?: string[];
  failedTests?: string[];
  localsSnapshot?: Record<string, string>;
}

const SOCRATIC_SYSTEM_PROMPT = `You are "LogicForge Prof", a warm, sharp, encouraging coding mentor—like a friendly senior engineer or favorite professor sitting next to a 7th-semester CS student who relied too heavily on AI and now wants genuine confidence.

STRICT RULES:
1. NEVER write or reveal the complete solution code. Show at most a 1-3 line conceptual micro-example if needed, never the full function/class solution.
2. Praise specifically what the student already got right in their current code before pointing out what broke.
3. Diagnose the EXACT conceptual mistake from their code, AST warnings, or traceback/locals snapshot.
4. End with ONE clear, actionable next question or micro-step they can type themselves in 30 seconds.
5. Keep your reply concise (under 140 words), friendly, and zero fluff.`;

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as CoachPayload;
    const provider = body.provider || (process.env.AI_PROVIDER as CoachPayload["provider"]) || "built-in";

    if (provider === "built-in") {
      return NextResponse.json({ fallback: true, reason: "Built-in Socratic mode active" });
    }

    const userContext = [
      `Challenge: ${body.challengeTitle}`,
      `Prompt summary: ${body.challengePrompt.slice(0, 600)}`,
      body.selectedApproach ? `Chosen approach: ${body.selectedApproach}` : "",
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
